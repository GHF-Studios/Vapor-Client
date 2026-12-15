#!/usr/bin/env python3
"""Download and verify fixed local Vapor candidate assets using trusted workflow code.

The candidate source checkout is data only: Git objects and TOML are read; no
candidate helper, build script, or archive member is ever executed or extracted.
"""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tarfile
import tomllib
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

REPOSITORY = 'GHF-Studios/Vapor-Client'
ASSETS = {'candidate.json', 'vapor-linux.tar.gz', 'vapor-windows.tar.gz'}
TARGETS = ['x86_64-unknown-linux-gnu', 'x86_64-pc-windows-gnullvm']
MAX_ARCHIVE_BYTES = 8 * 1024**3
MAX_JSON_BYTES = 1024**2
HEX40 = re.compile(r'[0-9a-f]{40}\Z')
HEX64 = re.compile(r'[0-9a-f]{64}\Z')
VERSION = re.compile(r'0\.5\.0-pre-alpha-(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\Z')


class CandidateError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise CandidateError(message)


def keys(value, expected, label):
    require(isinstance(value, dict) and set(value) == set(expected), f'{label} schema fields are invalid')


def integer(value, maximum, label):
    require(type(value) is int and 0 < value <= maximum, f'{label} size or identifier is invalid')


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f'duplicate JSON field: {key}')
        result[key] = value
    return result


def parse_json(raw):
    require(len(raw) <= MAX_JSON_BYTES, 'JSON exceeds size limit')
    return json.loads(raw, object_pairs_hook=unique_object)


def regular(path, maximum):
    require(not path.is_symlink() and path.is_file(), f'{path.name} must be a regular non-symlink file')
    integer(path.stat().st_size, maximum, path.name)


def load_json(path):
    regular(path, MAX_JSON_BYTES)
    return parse_json(path.read_bytes())


def validate_manifest(manifest, tag, repository):
    keys(manifest, ['candidate_id', 'schema', 'version', 'source', 'targets', 'toolchain', 'archives'], 'manifest')
    require(type(manifest['schema']) is int and manifest['schema'] == 1, 'manifest schema must be 1')
    require(matches(VERSION, manifest['version']), 'candidate version is malformed')
    require(matches(HEX64, manifest['candidate_id']), 'candidate_id must be SHA-256')
    body = {key: value for key, value in manifest.items() if key != 'candidate_id'}
    require(hashlib.sha256(canonical(body)).hexdigest() == manifest['candidate_id'], 'candidate_id does not match manifest body')
    require(tag == 'vapor-candidate-' + manifest['candidate_id'], 'candidate tag does not match candidate_id')
    source = manifest['source']
    keys(source, ['repository', 'commit', 'submodules'], 'source')
    require(repository == REPOSITORY and source['repository'] == repository, 'candidate repository identity mismatch')
    require(matches(HEX40, source['commit']), 'source commit must be a full Git SHA')
    require(isinstance(source['submodules'], list), 'submodule gitlinks must be a list')
    paths = []
    for link in source['submodules']:
        keys(link, ['path', 'commit'], 'submodule gitlink')
        path = link['path']
        require(isinstance(path, str) and path and '\\' not in path and ':' not in path
                and all(part not in ('', '.', '..') for part in path.split('/')),
                'submodule gitlink path is unsafe')
        require(matches(HEX40, link['commit']), 'submodule gitlink commit is malformed')
        paths.append(path)
    require(paths == sorted(set(paths)), 'submodule gitlinks must be unique and sorted')
    require(manifest['targets'] == TARGETS, 'candidate targets do not match supported pair')
    pin = manifest['toolchain']
    keys(pin, ['channel', 'version', 'date'], 'toolchain')
    require(pin['channel'] == 'stable' and isinstance(pin['version'], str)
            and re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', pin['version']), 'toolchain identity is malformed')
    require(isinstance(pin['date'], str) and re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', pin['date']),
            'toolchain date is malformed')
    date.fromisoformat(pin['date'])
    keys(manifest['archives'], ['linux', 'windows'], 'archives')
    for platform, entry in manifest['archives'].items():
        keys(entry, ['name', 'size', 'sha256'], 'archive')
        require(entry['name'] == f'vapor-{platform}.tar.gz', 'archive filename is not canonical')
        integer(entry['size'], MAX_ARCHIVE_BYTES, 'archive')
        require(matches(HEX64, entry['sha256']), 'archive SHA-256 is malformed')


def validate_release(release, tag, repository, manifest=None):
    require(repository == REPOSITORY, 'repository is not the supported Client repository')
    require(isinstance(release, dict), 'release metadata must be an object')
    integer(release.get('id'), 2**63 - 1, 'release')
    base = f'https://api.github.com/repos/{repository}/releases'
    require(release.get('url') == f'{base}/{release["id"]}', 'release repository identity mismatch')
    require(release.get('draft') is True, 'candidate release must remain a draft')
    require(release.get('tag_name') == tag and re.fullmatch(r'vapor-candidate-[0-9a-f]{64}', tag), 'release tag mismatch')
    # GitHub's release editor stores a branch name in target_commitish. The
    # candidate manifest's exact commit is the source identity; verify_source
    # checks that checkout and its recursive gitlinks against that commit.
    assets = release.get('assets')
    require(isinstance(assets, list) and len(assets) == len(ASSETS), 'release asset set is not exact')
    names = [asset.get('name') for asset in assets if isinstance(asset, dict)]
    require(len(names) == len(ASSETS) and all(isinstance(name, str) for name in names)
            and set(names) == ASSETS, 'release asset names must be fixed and unique')
    ids = set()
    for asset in assets:
        integer(asset.get('id'), 2**63 - 1, 'asset')
        require(asset['id'] not in ids, 'duplicate release asset id')
        ids.add(asset['id'])
        require(asset.get('url') == f'{base}/assets/{asset["id"]}', 'release asset repository URL mismatch')
        require(asset.get('state') == 'uploaded', 'release asset is not fully uploaded')
        integer(asset.get('size'), MAX_JSON_BYTES if asset['name'] == 'candidate.json' else MAX_ARCHIVE_BYTES, 'asset')
    if manifest is not None:
        sizes = {entry['name']: entry['size'] for entry in manifest['archives'].values()}
        require(all(asset['name'] not in sizes or asset['size'] == sizes[asset['name']] for asset in assets),
                'release asset size does not match manifest archive size')


def git(root, *args):
    result = subprocess.run(['git', '-C', str(root), *args], capture_output=True, text=True, check=False)
    require(result.returncode == 0, 'source Git verification failed: ' + result.stderr.strip())
    return result.stdout.strip()


def verify_reachability(root, commit):
    # Ignore tags: a newly-created candidate tag alone must not confer acceptance.
    refs = git(root, 'for-each-ref', '--format=%(refname)', 'refs/remotes/origin/main', 'refs/remotes/origin/dev').splitlines()
    require(any(subprocess.run(['git', '-C', str(root), 'merge-base', '--is-ancestor', commit, ref],
                               capture_output=True).returncode == 0 for ref in refs),
            'candidate source commit is not reachable from origin/main or origin/dev')


def verify_source(root, manifest):
    commit = manifest['source']['commit']
    require(git(root, 'rev-parse', 'HEAD') == commit, 'checked out source commit mismatch')
    verify_reachability(root, commit)
    pending = [(root, '', commit)]
    links = []
    while pending:
        repository, prefix, revision = pending.pop()
        require(Path(git(repository, 'rev-parse', '--show-toplevel')).resolve() == repository.resolve(),
                'submodule gitlink is not initialized')
        require(git(repository, 'rev-parse', 'HEAD') == revision, 'checked out submodule gitlink mismatch')
        for entry in git(repository, 'ls-tree', '-rz', revision).split('\0'):
            if not entry:
                continue
            header, relative = entry.split('\t', 1)
            mode, _kind, sha = header.split()
            if mode == '160000':
                nested = repository / relative
                require(not nested.is_symlink(), 'submodule gitlink is a symlink')
                path = prefix + relative
                links.append({'path': path, 'commit': sha})
                pending.append((nested, path + '/', sha))
    require(sorted(links, key=lambda link: link['path']) == manifest['source']['submodules'], 'recursive source gitlink provenance mismatch')
    # Read the committed pin as data, never import helpers from candidate source.
    pin_data = tomllib.loads(git(root / 'Vapor', 'show', 'HEAD:Workspace.vapor.toml'))
    pin = pin_data.get('toolchain', {})
    require({field: pin.get(field) for field in ('channel', 'version', 'date')} == manifest['toolchain'],
            'candidate toolchain does not match committed source pin')


def verify_archive_structure(path, platform, manifest):
    target = TARGETS[0 if platform == 'linux' else 1]
    seen = set()
    regular_files = set()
    metadata = {}
    expanded = 0
    with tarfile.open(path, 'r:gz') as archive:
        for count, member in enumerate(archive, 1):
            require(count <= 100_000, 'archive has too many members')
            name = member.name
            parts = PurePosixPath(name).parts
            require(name and not name.startswith('/') and '\\' not in name
                    and all(part != '..' and ':' not in part and (part == '.' or not part.endswith(('.', ' '))) for part in parts),
                    'archive contains unsafe paths')
            require(member.isfile() or member.isdir(), 'archive contains links or special files')
            normalized = '/'.join(part for part in parts if part != '.')
            folded = normalized.casefold()
            require(folded not in seen, 'archive contains duplicate or case-colliding paths')
            seen.add(folded)
            if member.isfile() and member.size > 0:
                regular_files.add(folded)
            expanded += member.size
            require(0 <= member.size and expanded <= MAX_ARCHIVE_BYTES, 'archive exceeds expanded size limit')
            if normalized.startswith('bin/x86_64-'):
                require(normalized == f'bin/{target}' or normalized.startswith(f'bin/{target}/'), 'archive contains wrong platform target')
            if normalized in ('Product.vapor.toml', 'Standalone-Release.vapor.toml',
                              'Vapor-Home.toml', 'Vapor-Instance.vapor.toml',
                              'metadata/toolchain.toml'):
                require(member.isfile() and member.size <= 64 * 1024, 'archive metadata must be bounded regular files')
                stream = archive.extractfile(member)
                require(stream is not None, 'archive metadata is unreadable')
                metadata[normalized] = tomllib.loads(stream.read(64 * 1024 + 1).decode())
    pin = metadata.get('metadata/toolchain.toml', {})
    require(type(pin.get('schema')) is int and pin['schema'] == 1
            and {field: pin.get(field) for field in ('channel', 'version', 'date')} == manifest['toolchain'],
            'archive toolchain metadata mismatch')
    product = metadata.get('Product.vapor.toml', {})
    identity = product.get('product', {})
    require(type(product.get('schema')) is int and product['schema'] == 1
            and identity.get('name') == 'vapor' and identity.get('organization') == 'ghf-studios',
            'archive product identity mismatch')
    product_id = 'ghf-studios/vapor'
    release = metadata.get('Standalone-Release.vapor.toml', {})
    require(type(release.get('schema')) is int and release['schema'] == 1
            and release.get('release', {}).get('product') == product_id,
            'archive standalone release policy mismatch')
    home = metadata.get('Vapor-Home.toml', {})
    require(type(home.get('schema')) is int and home['schema'] == 1
            and home.get('home', {}).get('product') == product_id,
            'archive Vapor home marker mismatch')
    instance = metadata.get('Vapor-Instance.vapor.toml', {})
    receipt = instance.get('instance', {})
    require(type(instance.get('schema')) is int and instance['schema'] == 1
            and receipt.get('product') == product_id
            and receipt.get('version') == manifest['version']
            and receipt.get('target') == target,
            'archive Vapor instance receipt identity/version/target mismatch')
    require('app.vapor.toml' not in seen,
            'archive includes App.vapor.toml instead of keeping app/depot metadata separate')
    suffix = '.exe' if platform == 'windows' else ''
    for binary in ('vapor', 'vapor-entrypoint', 'vapor-installer', 'vapor-setup', 'vapor-gui',
                   'vapor-client-service', 'vapor-ide-host', 'vapor-steam-provider'):
        require(f'bin/{target}/{binary}{suffix}' in regular_files, 'archive is missing required platform runtime files')


def verify_archives(directory, manifest):
    require(not directory.is_symlink() and directory.is_dir(), 'candidate directory must be a real directory')
    require({path.name for path in directory.iterdir()} == ASSETS, 'candidate directory asset set is not exact')
    # Verify both digests before parsing either tar archive.
    for entry in manifest['archives'].values():
        path = directory / entry['name']
        regular(path, MAX_ARCHIVE_BYTES)
        require(path.stat().st_size == entry['size'], 'archive size mismatch')
        with path.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        require(digest == entry['sha256'], 'archive SHA-256 mismatch')
    for platform, entry in manifest['archives'].items():
        verify_archive_structure(directory / entry['name'], platform, manifest)


class AssetRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        require(newurl.startswith('https://'), 'asset redirect must use HTTPS')
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected is not None:
            # GitHub serves assets from a signed CDN URL; never forward the token.
            redirected.remove_header('Authorization')
        return redirected


class GitHubAPI:
    def __init__(self, token, repository):
        require(bool(token), 'GH_TOKEN is required for authenticated draft retrieval')
        require(repository == REPOSITORY, 'unsupported repository')
        self.token = token
        self.base = f'https://api.github.com/repos/{repository}/'
        self.opener = build_opener(AssetRedirect())

    def open(self, path, *, binary=False):
        require(path.startswith(self.base), 'API URL escaped the supported repository')
        request = Request(path, headers={'Authorization': 'Bearer ' + self.token,
                          'Accept': 'application/octet-stream' if binary else 'application/vnd.github+json',
                          'X-GitHub-Api-Version': '2022-11-28'})
        return self.opener.open(request, timeout=60)

    def json(self, path):
        with self.open(self.base + path) as response:
            return parse_json(response.read(MAX_JSON_BYTES + 1))

    def pages(self, path):
        for page in range(1, 1001):
            values = self.json(f'{path}?per_page=100&page={page}')
            require(isinstance(values, list), 'GitHub inventory response must be an array')
            yield from values
            if len(values) < 100:
                return
        raise CandidateError('GitHub inventory exceeded pagination limit')

    def download(self, asset, output):
        with self.open(asset['url'], binary=True) as response, output.open('xb') as destination:
            remaining = asset['size']
            while True:
                chunk = response.read(min(1024**2, remaining + 1))
                if not chunk:
                    break
                remaining -= len(chunk)
                require(remaining >= 0, 'download exceeds declared asset size')
                destination.write(chunk)
            require(remaining == 0, 'download does not match declared asset size')


def download_candidate(args, api):
    require(re.fullmatch(r'vapor-candidate-[0-9a-f]{64}', args.candidate_tag), 'candidate tag is malformed')
    releases = [item for item in api.pages('releases') if item.get('tag_name') == args.candidate_tag]
    require(len(releases) == 1, 'exactly one authenticated draft candidate release must exist')
    release = releases[0]
    integer(release.get('id'), 2**63 - 1, 'release')
    release['assets'] = list(api.pages(f'releases/{release["id"]}/assets'))
    validate_release(release, args.candidate_tag, args.repository)
    args.directory.mkdir(parents=True, exist_ok=False)
    manifest_asset = next(asset for asset in release['assets'] if asset['name'] == 'candidate.json')
    api.download(manifest_asset, args.directory / 'candidate.json')
    manifest = load_json(args.directory / 'candidate.json')
    validate_manifest(manifest, args.candidate_tag, args.repository)
    validate_release(release, args.candidate_tag, args.repository, manifest)
    verify_reachability(args.source_root, manifest['source']['commit'])
    for asset in release['assets']:
        if asset['name'] != 'candidate.json':
            api.download(asset, args.directory / asset['name'])
    verify_archives(args.directory, manifest)
    args.release_metadata.write_bytes(canonical(release) + b'\n')
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['download', 'verify'])
    parser.add_argument('--directory', type=Path, required=True)
    parser.add_argument('--release-metadata', type=Path, required=True)
    parser.add_argument('--candidate-tag', required=True)
    parser.add_argument('--repository', default=REPOSITORY)
    parser.add_argument('--source-root', type=Path, required=True)
    parser.add_argument('--github-output', type=Path)
    args = parser.parse_args(argv)
    try:
        if args.operation == 'download':
            manifest = download_candidate(args, GitHubAPI(os.environ.get('GH_TOKEN', ''), args.repository))
        else:
            manifest = load_json(args.directory / 'candidate.json')
            validate_manifest(manifest, args.candidate_tag, args.repository)
            release = load_json(args.release_metadata)
            validate_release(release, args.candidate_tag, args.repository, manifest)
            verify_source(args.source_root, manifest)
            verify_archives(args.directory, manifest)
        outputs = {'version': manifest['version'], 'source_commit': manifest['source']['commit'],
                   'candidate_id': manifest['candidate_id']}
        if args.github_output:
            with args.github_output.open('a') as output:
                for key, value in outputs.items():
                    output.write(f'{key}={value}\n')
        print(json.dumps(outputs, sort_keys=True))
    except (CandidateError, OSError, ValueError, tarfile.TarError, URLError) as error:
        print(f'candidate verification error: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
