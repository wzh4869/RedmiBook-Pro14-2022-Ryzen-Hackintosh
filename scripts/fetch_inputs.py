#!/usr/bin/env python3
"""Download pinned public EFI dependencies to the local build directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import urllib.error
import urllib.parse
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def github_token():
    for name in ('GITHUB_TOKEN', 'GH_TOKEN'):
        if os.environ.get(name):
            return os.environ[name]
    try:
        result = subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip() or None


class StripAuthOnCrossOriginRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        redirect = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirect is not None:
            old = urllib.parse.urlsplit(req.full_url)
            new = urllib.parse.urlsplit(redirect.full_url)
            if (old.scheme, old.netloc) != (new.scheme, new.netloc):
                for mapping in (redirect.headers, redirect.unredirected_hdrs):
                    for name in [k for k in mapping if k.lower() == 'authorization']:
                        del mapping[name]
        return redirect


def fetch(url, destination, headers, timeout):
    temporary = destination.with_suffix(destination.suffix + '.download')
    request = urllib.request.Request(url, headers=headers)
    opener = urllib.request.build_opener(StripAuthOnCrossOriginRedirect())
    with opener.open(request, timeout=timeout) as response, temporary.open('wb') as output:
        shutil.copyfileobj(response, output)
    temporary.replace(destination)


def github_artifact_member(record, archive, cache):
    if record.get('artifact_member') is None:
        return archive
    member = cache / Path(record['artifact_member']).name
    with zipfile.ZipFile(archive) as package:
        try:
            data = package.read(record['artifact_member'])
        except KeyError:
            raise ValueError(f"Artifact member missing: {record['artifact_member']}")
    if hashlib.sha256(data).hexdigest() != record['member_sha256']:
        raise ValueError(f"Artifact member checksum differs: {record['artifact_member']}")
    member.write_bytes(data)
    return member


def download(record, cache):
    path = cache / record['asset']
    if not path.exists():
        if record.get('provider') == 'github-actions-artifact':
            token = github_token()
            if not token:
                raise ValueError(
                    f"{record['name']} is pinned to GitHub Actions artifact {record['artifact_id']}; "
                    'run `gh auth login` or set GITHUB_TOKEN'
                )
            print('Downloading', record['name'], '(GitHub Actions artifact)', flush=True)
            try:
                fetch(record['url'], path, {
                    'User-Agent': 'RedmiBook-EFI-build',
                    'Accept': 'application/vnd.github+json',
                    'X-GitHub-Api-Version': '2022-11-28',
                    'Authorization': 'Bearer ' + token,
                }, 300)
            except urllib.error.HTTPError as exc:
                if exc.code in (401, 403, 404, 410):
                    raise ValueError(
                        f"{record['name']} GitHub Actions artifact {record['artifact_id']} failed "
                        f"with HTTP {exc.code}; upstream Actions artifacts normally expire after "
                        f"90 days or require valid GitHub auth. Place the archive at {path} "
                        f"(via --cache) or rebuild from pinned upstream source."
                    ) from exc
                raise
        else:
            print('Downloading', record['name'], flush=True)
            fetch(record['url'], path, {'User-Agent': 'RedmiBook-EFI-build'}, 120)
    if hashlib.sha256(path.read_bytes()).hexdigest() != record['sha256']:
        raise ValueError(f'Archive checksum differs: {path}; remove it and retry')
    return github_artifact_member(record, path, cache)


def extract(archive, destination):
    with zipfile.ZipFile(archive) as package:
        for member in package.infolist():
            path = Path(member.filename)
            if path.is_absolute() or '..' in path.parts:
                raise ValueError('Invalid archive member: ' + member.filename)
        package.extractall(destination)


def unique_bundle(folder, name):
    matches = [p for p in folder.rglob(name) if p.is_dir() and '__MACOSX' not in p.parts]
    if len(matches) != 1:
        raise ValueError(f'Expected one {name} in {folder}, found {len(matches)}')
    return matches[0]


def bundle_source(expanded, name):
    top_level = expanded / name
    if top_level.is_dir():
        return top_level
    return unique_bundle(expanded, name)


def copy_bundle(source, target):
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(source, target)


def build_source_bundle(expanded, record, output):
    sources = [p.parent for p in expanded.rglob('Makefile')]
    if len(sources) != 1:
        raise ValueError(f"Expected one Makefile for {record['name']}, found {len(sources)}")
    spec = record['source_build']
    print('Building', record['name'], 'from source', flush=True)
    subprocess.run(spec['command'], cwd=sources[0], check=True)
    copy_bundle(sources[0] / spec['bundle'], output / record['bundles'][0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'build/inputs')
    parser.add_argument('--cache', type=Path, default=ROOT / 'build/downloads')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    args.cache.mkdir(parents=True, exist_ok=True)
    records = json.loads((ROOT / 'sources.lock.json').read_text())['artifacts']
    for record in records:
        archive = download(record, args.cache)
        if record['name'] == 'AppleMCEReporterDisabler':
            target = args.output / 'AppleMCEReporterDisabler.kext/Contents'
            target.mkdir(parents=True, exist_ok=True)
            shutil.copy2(archive, target / 'Info.plist')
            continue
        expanded = args.cache / (record['name'] + '-extracted')
        if expanded.exists():
            shutil.rmtree(expanded)
        extract(archive, expanded)
        if record['name'] == 'OpenCorePkg':
            target = args.output / 'OpenCorePkg'
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(expanded, target)
        if record.get('source_build'):
            build_source_bundle(expanded, record, args.output)
        for name in record['bundles']:
            if record.get('source_build'):
                continue
            copy_bundle(bundle_source(expanded, name), args.output / name)
        for nested in record.get('nested_bundles', []):
            copy_bundle(expanded / nested['from'], args.output / nested['name'])
    print('Inputs:', args.output)
    print('Still required: locally built GPU and Bluetooth; IOSkywalkFamily, IO80211FamilyLegacy, AMFIPass via prepare_compat.py.')


if __name__ == '__main__':
    main()
