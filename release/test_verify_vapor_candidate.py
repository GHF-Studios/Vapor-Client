#!/usr/bin/env python3
"""Exercise the hosted candidate trust boundary using real Git and tar fixtures."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
from types import SimpleNamespace
from unittest.mock import patch
import unittest

SCRIPT = Path(__file__).with_name('verify-vapor-candidate.py')
REPOSITORY = 'GHF-Studios/Vapor-Client'
VERSION = '0.5.0-pre-alpha-1.2.3'
SPEC = importlib.util.spec_from_file_location('candidate_verifier', SCRIPT)

PIN = {'channel': 'stable', 'version': '1.97.0', 'date': '2026-07-09'}
TARGETS = ['x86_64-unknown-linux-gnu', 'x86_64-pc-windows-gnullvm']


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()


class CandidateVerificationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'source'
        self.source.mkdir()
        self.git(self.source, 'init', '-q')
        self.git(self.source, 'config', 'user.name', 'Candidate tests')
        self.git(self.source, 'config', 'user.email', 'candidate@example.invalid')
        self.git(self.source, 'remote', 'add', 'origin', 'https://github.com/' + REPOSITORY)
        # A real recursive submodule tree; no network or candidate code is executed.
        self.submodule = self.source / 'Vapor'
        self.submodule.mkdir()
        self.git(self.submodule, 'init', '-q')
        self.git(self.submodule, 'config', 'user.name', 'Candidate tests')
        self.git(self.submodule, 'config', 'user.email', 'candidate@example.invalid')
        (self.submodule / 'Workspace.vapor.toml').write_text(
            '[toolchain]\nchannel="stable"\nversion="1.97.0"\ndate="2026-07-09"\n')
        self.subcommit = self.commit(self.submodule)
        self.git(self.source, 'update-index', '--add', '--cacheinfo', '160000', self.subcommit, 'Vapor')
        self.commit_id = self.commit(self.source)
        self.git(self.source, 'update-ref', 'refs/remotes/origin/dev', self.commit_id)
        self.directory = self.root / 'payload'
        self.directory.mkdir()
        archives = {}
        for platform, target in zip(('linux', 'windows'), TARGETS):
            name = f'vapor-{platform}.tar.gz'
            archive = self.directory / name
            suffix = '.exe' if platform == 'windows' else ''
            files = {
                'Product.vapor.toml': b'schema=1\n[product]\nname="vapor"\norganization="ghf-studios"\n',
                'Standalone-Release.vapor.toml': (
                    'schema=1\n[release]\nproduct="ghf-studios/vapor"\n'
                    '[ecosystem]\nreference="ghf-studios/vapor"\n'
                    '[registry]\nendpoint="https://vapor.ghf-studios.site/api/registry"\n'
                    '[payload]\ntargets=["x86_64-unknown-linux-gnu","x86_64-pc-windows-gnullvm"]\n'
                    'directories=["bin","docs","examples","metadata","resources"]\n'
                ).encode(),
                'Vapor-Home.toml': b'schema=1\n[home]\nproduct="ghf-studios/vapor"\n',
                'Vapor-Instance.vapor.toml': (
                    f'schema=1\n[instance]\nproduct="ghf-studios/vapor"\n'
                    f'version="{VERSION}"\ntarget="{target}"\n'
                ).encode(),
                'metadata/toolchain.toml': b'schema=1\nchannel="stable"\nversion="1.97.0"\ndate="2026-07-09"\n',
                **{f'bin/{target}/{binary}{suffix}': b'fixture executable' for binary in (
                    'vapor-entrypoint', 'vapor', 'vapor-installer', 'vapor-setup', 'vapor-gui',
                    'vapor-client-service', 'vapor-ide-host', 'vapor-steam-provider')},
            }
            self.write_archive(archive, files)
            archives[platform] = {'name': name, 'size': archive.stat().st_size,
                                  'sha256': hashlib.sha256(archive.read_bytes()).hexdigest()}
        self.manifest = {'schema': 1, 'version': VERSION,
                         'source': {'repository': REPOSITORY, 'commit': self.commit_id,
                                    'submodules': [{'path': 'Vapor', 'commit': self.subcommit}]},
                         'targets': TARGETS, 'toolchain': PIN, 'archives': archives}
        self.metadata_path = self.root / 'release.json'
        self.release = {'id': 42, 'draft': True, 'target_commitish': self.commit_id,
                        'url': f'https://api.github.com/repos/{REPOSITORY}/releases/42'}
        self.save()

    def git(self, root, *args):
        return subprocess.run(['git', '-C', str(root), *args], check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit(self, root):
        self.git(root, 'add', '--all')
        self.git(root, 'commit', '-qm', 'fixture')
        return self.git(root, 'rev-parse', 'HEAD')

    def write_archive(self, path, files):
        with tarfile.open(path, 'w:gz') as archive:
            for name, data in files.items():
                member = tarfile.TarInfo(name)
                member.size = len(data)
                archive.addfile(member, io.BytesIO(data))

    def save(self):
        self.manifest.pop('candidate_id', None)
        self.manifest['candidate_id'] = hashlib.sha256(canonical(self.manifest)).hexdigest()
        self.tag = 'vapor-candidate-' + self.manifest['candidate_id']
        (self.directory / 'candidate.json').write_bytes(canonical(self.manifest) + b'\n')
        self.release['tag_name'] = self.tag
        self.release['assets'] = [
            {'id': number, 'name': path.name, 'size': path.stat().st_size, 'state': 'uploaded',
             'url': f'https://api.github.com/repos/{REPOSITORY}/releases/assets/{number}'}
            for number, path in enumerate(sorted(self.directory.iterdir()), 1)]
        self.metadata_path.write_text(json.dumps(self.release))

    def run_verifier(self, *extra):
        return subprocess.run([sys.executable, str(SCRIPT), 'verify', '--directory', str(self.directory),
                               '--release-metadata', str(self.metadata_path), '--candidate-tag', self.tag,
                               '--repository', REPOSITORY, '--source-root', str(self.source), *extra],
                              capture_output=True, text=True)

    def reject(self, expected, *extra):
        result = self.run_verifier(*extra)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn(expected, result.stderr)

    def test_accepts_exact_draft_source_gitlinks_and_archives(self):
        result = self.run_verifier()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['version'], VERSION)

    def test_rejects_app_manifest_as_vapor_instance_receipt(self):
        path = self.directory / 'vapor-linux.tar.gz'
        with tarfile.open(path, 'r:gz') as archive:
            files = {member.name: archive.extractfile(member).read()
                     for member in archive if member.isfile()}
        files.pop('Vapor-Instance.vapor.toml')
        files['App.vapor.toml'] = f'[root]\nname="vapor"\nversion="{VERSION}"\n'.encode()
        self.write_archive(path, files)
        self.manifest['archives']['linux'].update(size=path.stat().st_size,
            sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        self.save()
        self.reject('instance receipt')

    def test_rejects_wrong_dispatch_tag(self):
        self.reject('tag', '--candidate-tag', 'vapor-candidate-' + '0' * 64)

    def test_rejects_non_draft_release(self):
        self.release['draft'] = False
        self.metadata_path.write_text(json.dumps(self.release))
        self.reject('draft')

    def test_rejects_wrong_repository_release_url(self):
        self.release['url'] = 'https://api.github.com/repos/attacker/fork/releases/42'
        self.metadata_path.write_text(json.dumps(self.release))
        self.reject('repository')

    def test_rejects_unexpected_or_duplicate_assets(self):
        for name in ('helper.sh', 'candidate.json'):
            with self.subTest(name=name):
                self.save()
                self.release['assets'].append({'name': name, 'size': 1, 'id': 999})
                self.metadata_path.write_text(json.dumps(self.release))
                self.reject('asset')

    def test_accepts_branch_target_when_manifest_pins_exact_source_commit(self):
        self.release['target_commitish'] = 'dev'
        self.metadata_path.write_text(json.dumps(self.release))
        result = self.run_verifier()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_manifest_source_commit_that_differs_from_checked_out_source(self):
        self.manifest['source']['commit'] = '0' * 40
        self.save()
        self.reject('checked out source commit mismatch')

    def test_rejects_unreachable_source_commit(self):
        self.git(self.source, 'update-ref', '-d', 'refs/remotes/origin/dev')
        self.reject('reachable')

    def test_rejects_checked_out_source_mismatch(self):
        (self.source / 'later').write_text('later')
        self.commit(self.source)
        self.reject('source')

    def test_rejects_gitlink_mismatch(self):
        self.manifest['source']['submodules'][0]['commit'] = '0' * 40
        self.save()
        self.reject('gitlink')

    def test_rejects_missing_gitlink(self):
        self.manifest['source']['submodules'] = []
        self.save()
        self.reject('gitlink')

    def test_rejects_hash_mismatch(self):
        path = self.directory / 'vapor-linux.tar.gz'
        raw = path.read_bytes()
        path.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
        self.reject('SHA-256')

    def test_rejects_wrong_target_toolchain_and_schema(self):
        for field, value, message in [('targets', TARGETS[::-1], 'targets'),
                                      ('schema', True, 'schema'),
                                      ('toolchain', {**PIN, 'version': '1.0.0'}, 'toolchain')]:
            with self.subTest(field=field):
                original = self.manifest[field]
                self.manifest[field] = value
                self.save()
                self.reject(message)
                self.manifest[field] = original

    def test_rejects_candidate_id_not_matching_body(self):
        self.manifest['version'] = '0.5.0-pre-alpha-9.9.9'
        (self.directory / 'candidate.json').write_bytes(canonical(self.manifest) + b'\n')
        self.reject('candidate_id')

    def test_rejects_oversized_and_renamed_archives(self):
        for field, value in [('size', 8 * 1024**3 + 1), ('name', '../vapor-linux.tar.gz')]:
            with self.subTest(field=field):
                old = self.manifest['archives']['linux'][field]
                self.manifest['archives']['linux'][field] = value
                self.save()
                self.reject('archive')
                self.manifest['archives']['linux'][field] = old

    def test_rejects_archive_symlink(self):
        path = self.directory / 'vapor-linux.tar.gz'
        path.rename(self.root / path.name)
        path.symlink_to(self.root / path.name)
        self.reject('regular')

    def test_rejects_unsafe_or_wrong_platform_tar_without_extracting(self):
        for member in ('../escaped', 'bin/x86_64-pc-windows-gnullvm/vapor.exe'):
            with self.subTest(member=member):
                path = self.directory / 'vapor-linux.tar.gz'
                self.write_archive(path, {member: b'payload'})
                self.manifest['archives']['linux'].update(size=path.stat().st_size,
                    sha256=hashlib.sha256(path.read_bytes()).hexdigest())
                self.save()
                self.reject('archive')
                self.assertFalse((self.root / 'escaped').exists())

    def test_never_executes_candidate_helpers(self):
        # Files in a data-only source checkout must never be treated as verifier code.
        marker = self.root / 'executed'
        (self.source / 'verify-vapor-candidate.py').write_text(f'open({str(marker)!r}, "w").write("bad")')
        result = self.run_verifier()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(marker.exists())

    def load_verifier(self):
        module = importlib.util.module_from_spec(SPEC)
        SPEC.loader.exec_module(module)
        return module

    def download_fixture(self, *, extra_bytes=False):
        verifier = self.load_verifier()
        api = verifier.GitHubAPI('fixture-token', REPOSITORY)
        base = f'https://api.github.com/repos/{REPOSITORY}/'
        pages = {
            base + 'releases?per_page=100&page=1': canonical([{'tag_name': 'unrelated'}] * 100),
            base + 'releases?per_page=100&page=2': canonical([self.release]),
            base + 'releases/42/assets?per_page=100&page=1': canonical(self.release['assets']),
            **{asset['url']: (self.directory / asset['name']).read_bytes()
               for asset in self.release['assets']},
        }
        if extra_bytes:
            asset = next(item for item in self.release['assets'] if item['name'] == 'vapor-linux.tar.gz')
            pages[asset['url']] += b'overrun'
        def open_response(request, timeout):
            # Requests use the real API adapter; only network I/O is replaced.
            if request.get_header('Authorization') != 'Bearer fixture-token':
                raise AssertionError('missing authentication')
            return io.BytesIO(pages[request.full_url])
        args = SimpleNamespace(candidate_tag=self.tag, repository=REPOSITORY,
                               directory=self.root / 'downloaded',
                               release_metadata=self.root / 'download-release.json', source_root=self.source)
        with patch.object(api.opener, 'open', side_effect=open_response):
            manifest = verifier.download_candidate(args, api)
        return args, manifest

    def test_authenticated_download_finds_draft_after_first_page(self):
        args, manifest = self.download_fixture()
        self.assertEqual(manifest['source']['commit'], self.commit_id)
        self.assertEqual({path.name for path in args.directory.iterdir()},
                         {'candidate.json', 'vapor-linux.tar.gz', 'vapor-windows.tar.gz'})
        self.assertEqual((args.directory / 'vapor-linux.tar.gz').read_bytes(),
                         (self.directory / 'vapor-linux.tar.gz').read_bytes())

    def test_download_rejects_response_larger_than_declared_asset(self):
        with self.assertRaisesRegex(ValueError, 'download exceeds'):
            self.download_fixture(extra_bytes=True)
        self.assertFalse((self.root / 'download-release.json').exists())

    def test_download_requires_authentication(self):
        verifier = self.load_verifier()
        with self.assertRaisesRegex(ValueError, 'GH_TOKEN'):
            verifier.GitHubAPI('', REPOSITORY)

    def test_asset_redirect_does_not_forward_token_to_cdn(self):
        from urllib.request import Request
        verifier = self.load_verifier()
        request = Request('https://api.github.com/repos/' + REPOSITORY + '/releases/assets/1',
                          headers={'Authorization': 'Bearer secret', 'Accept': 'application/octet-stream'})
        result = verifier.AssetRedirect().redirect_request(
            request, None, 302, 'Found', {}, 'https://release-assets.githubusercontent.com/asset?signature=fixture')
        self.assertIsNone(result.get_header('Authorization'))
        with self.assertRaisesRegex(ValueError, 'HTTPS'):
            verifier.AssetRedirect().redirect_request(request, None, 302, 'Found', {}, 'http://example.invalid/asset')

    def test_rejects_duplicate_json_fields(self):
        path = self.directory / 'candidate.json'
        raw = path.read_text().replace('"schema":1', '"schema":1,"schema":1')
        path.write_text(raw)
        self.reject('duplicate JSON')

    def test_rejects_directory_masquerading_as_runtime_executable(self):
        path = self.directory / 'vapor-linux.tar.gz'
        with tarfile.open(path, 'r:gz') as archive:
            members = [(member, archive.extractfile(member).read()) for member in archive]
        with tarfile.open(path, 'w:gz') as archive:
            for member, data in members:
                if member.name.endswith('/vapor-setup'):
                    member.type = tarfile.DIRTYPE
                    member.size = 0
                    archive.addfile(member)
                else:
                    archive.addfile(member, io.BytesIO(data))
        self.manifest['archives']['linux'].update(size=path.stat().st_size,
            sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        self.save()
        self.reject('runtime')

    def test_checks_nested_gitlinks_recursively(self):
        nested = self.submodule / 'Nested'
        nested.mkdir()
        self.git(nested, 'init', '-q')
        self.git(nested, 'config', 'user.name', 'Candidate tests')
        self.git(nested, 'config', 'user.email', 'candidate@example.invalid')
        (nested / 'file').write_text('nested')
        nested_commit = self.commit(nested)
        self.git(self.submodule, 'update-index', '--add', '--cacheinfo', '160000', nested_commit, 'Nested')
        subcommit = self.commit(self.submodule)
        self.commit_id = self.commit(self.source)
        self.git(self.source, 'update-ref', 'refs/remotes/origin/dev', self.commit_id)
        self.manifest['source']['commit'] = self.commit_id
        self.manifest['source']['submodules'] = [
            {'path': 'Vapor', 'commit': subcommit}, {'path': 'Vapor/Nested', 'commit': nested_commit}]
        self.release['target_commitish'] = self.commit_id
        self.save()
        result = self.run_verifier()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.manifest['source']['submodules'].pop()
        self.save()
        self.reject('gitlink')


if __name__ == '__main__':
    unittest.main()
