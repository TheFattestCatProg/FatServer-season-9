#!/usr/bin/python3
import json
import os
import shutil
import sys
from collections.abc import Iterable
from typing import NotRequired, TypedDict
from urllib import request
from urllib.error import HTTPError
from urllib.parse import quote, urlencode

TARGET_DIR = 'container-build/mods/'
CACHE_DIR = 'local-mods-repo/download-cache/'
GAME_VERSION = '26.3'
GAME_LOADER  = 'fabric'

type ModId = str
type Filter = str
class ModInfo(TypedDict):
    link: str
    deps: NotRequired[list[ModId]]
    tags: NotRequired[list[str]]


# Possible prefixes:
# - <id>           - add id to profile
# - !<id>          - remove id from profile
# - from:<profile> - extend from other profile
# - tag:<tag>      - find all ids by tag
# - tag:&<tag>     - intersect by tag with current tagset (mods got by other tags in current profile)
# - tag:&!<tag>    - like tag:& but with invert
PROFILES: dict[str, list[ModId | Filter]] = {
    'core': [
        'fabric-api',
        'simple-voice-chat',
        'carry-on',
        'immersive-aircraft',
        'farmers-delight',
        'nethers-delight',
        'oceans-delight',
        'stonecutter-damage',
        'universal-graves',
        'journey-map',
        '!peptics-atlas-map',
        'pizza-plus',
        'upgrade-items',

        '!geotectonic',
        'tectonic',
        '!terralith',
        'biomes-o-plenty',
        'tough-as-nails',
        'serene-seasons',

        'rrv', 'jade'
    ],
    'client-minimal': [
        'from:core',
        'rvv-recipes-extension',
        'tag:optimization',
        'tag:&!server-only',
        '!rei',

        'appleskin', 'shulkerbox-tooltip',
        'emoji-type',
    ],
    'client-full': [
        'from:client-minimal',
        'iris',
        'tag:qol',
        'tag:beauty',
        'tag:funny',
        '!rei',
    ],
    'server': [
        'from:core',

        'tag:optimization',
        'tag:server-util',
        'tag:&!client-only'
    ],
}

# Possible prefixes:
# - file://<path>
# - modrinth://<name?>@<version>
# - url like https://<url body>
MODINFO: dict[ModId, ModInfo] = {
    'fabric-api': {
        'link': 'modrinth://@0.170.0+26.3',
    },
    'simple-voice-chat': {
        'link': 'modrinth://@fabric-2.6.28+26.3'
    },
    'farmers-delight': {
        'link': 'modrinth://farmers-delight-refabricated@26.3-3.6.32',
    },
    'nethers-delight': {
        'link': 'modrinth://my-nethers-delight-refabricated@3.3.0-1.10.4+26.3',
        'deps': ['farmers-delight']
    },
    'oceans-delight': {
        'link': 'modrinth://oceans-delight-expanded@1.0.5+fabric.26.3',
        'deps': ['farmers-delight']
    },
    'carry-on': {
        'link': 'modrinth://@2.12.4',
    },
    'immersive-aircraft': {
        'link': 'modrinth://@1.8.0+26.3'
    },
    'sodium': {
        'link': 'modrinth://@mc26.3-0.9.3-fabric',
        'tags': ['client-only', 'optimization']
    },
    'iris': {
        'link': 'modrinth://@1.12.3+26.3-fabric',
        'deps': ['sodium'],
        'tags': ['client-only']
    },
    'jade': {
        'link': 'modrinth://@26.3.5+fabric',
        'tags': ['qol']
    },
    'rei': {
        'link': 'modrinth://@26.3.825+fabric',
        'deps': ['architectury-api'],
        'tags': ['qol', 'client-only']
    },
    'lithosphere': {
        'link': 'modrinth://@1.9+mod'
    },
    'noisium': {
        'link': 'modrinth://noisiumed@3.1.0',
        'tags': ['optimization']
    },
    'c2me': {
        'link': 'modrinth://c2me-fabric@0.4.2-alpha.0.134+26.3',
        'tags': ['optimization']
    },
    'architectury-api': {
        'link': 'modrinth://@22.1.9+fabric'
    },
    'modmenu': {
        'link': 'modrinth://@21.0.3',
        'tags': ['qol', 'client-only']
    },
    'rrv': {
        'link': 'modrinth://@8.11.3+26.3-fabric',
        'tags': ['qol']
    },
    'rvv-recipes-extension': {
        'link': 'file://local-mods-repo/aircraft-recipes-hider.jar',
        'deps': ['immersive-aircraft'],
        'tags': ['client-only']
    },
    'lithium': {
        'link': 'modrinth://@mc26.3-0.26.6-fabric',
        'tags': ['optimization']
    },
    'ferrite-core': {
        'link': 'modrinth://@9.0.0-fabric',
        'tags': ['optimization']
    },
    'tectonic': {
        'link': 'modrinth://@3.0.32-fabric-26.3',
        'deps': ['lithostitched']
    },
    'terralith': {
        'link': 'modrinth://@2.6.5+26.3',
        'deps': ['lithostitched']
    },
    'biomes-o-plenty': {
        'link': 'modrinth://@26.3.0.0.22',
        'deps': ['glitchcore', 'terrablender']
    },
    'lithostitched': {
        'link': 'modrinth://@2.0.8-fabric-26.3'
    },
    'terrablender': {
        'link': 'modrinth://@26.3.0.0.9'
    },
    'glitchcore': {
        'link': 'modrinth://@26.3.0.0.5'
    },
    'geotectonic': {
        'link': 'modrinth://@2.4.0'
    },
    'skin-preview': {
        'link': 'modrinth://@1.0.0',
        'tags': ['client-only', 'funny']
    },
    '3d-skin-layers': {
        'link': 'modrinth://3dskinlayers@1.12.0',
        'tags': ['beauty', 'client-only']
    },
    'entity-culling': {
        'link': 'modrinth://entityculling@1.12.3',
        'tags': ['optimization', 'client-only']
    },
    'subtle-effects': {
        'link': 'modrinth://@1.15.3',
        'deps': ['fzzy-config'],
        'tags': ['beauty', 'client-only']
    },
    'not-enough-animations': {
        'link': 'modrinth://@1.12.8',
        'tags': ['beauty', 'client-only']
    },
    'smooth-chat': {
        'link': 'modrinth://chatanimation@1.3.6+fabric-26.3',
        'tags': ['beauty', 'client-only']
    },
    'sound-physics-remastered': {
        'link': 'modrinth://@fabric-1.5.5+26.3',
        'tags': ['beauty', 'client-only']
    },
    'stonecutter-damage': {
        'link': 'modrinth://@mcmeta-95-129_26.1-26.4+mod',
    },
    'better-fabric-console': {
        'link': 'modrinth://@2.1.1',
        'deps': ['adventure-platform'],
        'tags': ['server-util']
    },
    'auth': {
        'link': 'modrinth://easyauth@3.5.3',
        'tags': ['server-util']
    },
    'fzzy-config': {
        'link': 'modrinth://@0.7.7+fix3+26.3',
        'deps': ['kotlin-language'],
    },
    'kotlin-language': {
        'link': 'modrinth://fabric-language-kotlin@1.14.4+kotlin.2.5.0'
    },
    'universal-graves': {
        'link': 'modrinth://@3.13.0+26.3',
        'deps': ['polymer']
    },
    'tough-as-nails': {
        'link': 'modrinth://@21.11.0.17',
        'deps': ['glitchcore']
    },
    'serene-seasons': {
        'link': 'modrinth://@26.1.2.0.12',
        'deps': ['glitchcore']
    },
    'polymer': {
        'link': 'modrinth://@0.18.8+26.3',
    },
    'journey-map': {
        'link': 'modrinth://journeymap@26.3-6.0.12+fabric',
    },
    'keybind-atlas': {
        'link': 'modrinth://@3.0.0',
        'tags': ['qol', 'client-only']
    },
    'peptics-atlas-map': {
        'link': 'modrinth://@1.9.4+26.3'
    },
    'lamb-dynamic-lights': {
        'link': 'modrinth://lambdynamiclights@4.13.1+26.3',
        'tags': ['beauty', 'client-only']
    },
    'adventure-platform': {
        'link': 'modrinth://adventure-platform-mod@7.2.0'
    },
    'alternate-current': {
        'link': 'modrinth://@mc26.3-1.9.0',
        'tags': ['optimization']
    },
    'emoji-type': {
        'link': 'modrinth://@3.2.0-26.2-fabric',
        'tags': ['funny', 'client-only']
    },
    'fast-backups': {
        'link': 'modrinth://fastback@0.35.0+26.3.0',
        'tags': ['server-util']
    },
    'log-filter': {
        'link': 'modrinth://console-spam-fix-reborn@2.1.0',
        'tags': ['server-util']
    },
    'appleskin': {
        'link': 'modrinth://@3.0.10+mc26.3',
        'tags': ['qol', 'client-only']
    },
    'shulkerbox-tooltip': {
        'link': 'modrinth://shulkerboxtooltip@5.4.3+26.3-fabric',
        'tags': ['qol', 'client-only']
    },
    'punchy': {
        'link': 'modrinth://punchy-fpa@3.2c',
        'tags': ['beauty', 'client-only']
    },
    'better-tab': {
        'link': 'modrinth://bettertab@2.3.0+26.3',
        'deps': ['yacl'],
        'tags': ['beauty', 'client-only']
    },
    'chat-heads': {
        'link': 'modrinth://@1.3.8',
        'deps': ['cloth-config'],
        'tags': ['beauty', 'client-only']
    },
    'yacl': {
        'link': 'modrinth://@3.9.12+26.3-fabric'
    },
    'cloth-config': {
        'link': 'modrinth://@26.3.172+fabric'
    },
    'inventory-particles': {
        'link': 'modrinth://@5.2.0+26.3+fabric',
        'deps': ['mossylib'],
        'tags': ['beauty', 'client-only']
    },
    'mossylib': {
        'link': 'modrinth://@2.3.0+26.3+fabric'
    },
    'create': {
        'link': 'modrinth://create-fly@26.3-6.0.9-3'
    },
    'let-me-despawn': {
        'link': 'modrinth://lmd@1.26.11.1',
        'deps': ['almanac', 'dungeon-config'],
        'tags': ['optimization']
    },
    'almanac': {
        'link': 'modrinth://@1.26.11.1',
    },
    'dungeon-config': {
        'link': 'modrinth://dungeonconfig@1.26.11.1'
    },
    'pizza-plus': {
        'link': 'modrinth://@2026.1'
    },
    'scalable-lux': {
        'link': 'modrinth://scalablelux@0.3.0-alpha.0.7+26.3',
        'tags': ['optimization']
    },
    'async': {
        'link': 'modrinth://@0.2.6-hotfix+alpha-26.3',
        'tags': ['optimization', 'server-only']
    },
    'tt20': {
        'link': 'modrinth://@0.9.4',
        'tags': ['optimization', 'server-only']
    },
    'mine-tracer': {
        'link': 'modrinth://@1.16.9',
        'tags': ['server-util']
    },
    'upgrade-items': {
        'link': 'modrinth://@1.3.0'
    }
}

class ProcessingError(RuntimeError):
    pass

def modrinth_file_url(project: str, version: str) -> str:
    params = urlencode({
        'loaders': json.dumps([GAME_LOADER]),
        'game_versions': json.dumps([GAME_VERSION]),
        'include_changelog': 'false',
    })

    url = (
        f'https://api.modrinth.com/v2/project/'
        f'{quote(project, safe="")}/version?{params}'
    )

    req = request.Request(
        url,
        headers={'User-Agent': 'mod-manager/1.0'}
    )

    try:
        with request.urlopen(req, timeout=30) as response:
            versions = json.load(response)
    except HTTPError as e:
        raise ProcessingError(f'Cannot get url {req.full_url}, status: {e.status}')

    selected = next(
        (v for v in versions if v['version_number'] == version),
        None
    )

    if selected is None:
        raise ProcessingError(f'No compatible version {version!r} or {project!r}')

    files = selected['files']
    file = next((f for f in files if f['primary']), files[0])

    return file['url']

def form_profile(name: str) -> set[ModId]:
    idset = set()
    tagset = set()

    for entry in PROFILES[name]:
        if entry.startswith('tag:'):
            tagname = entry[4:]

            # Apply for current tagset
            if tagname.startswith('&'):
                tagname = tagname[1:]
                exclusive = False
                if tagname.startswith('!'):
                    exclusive = True
                    tagname = tagname[1:]

                for id in tagset.copy():
                    if (tagname in MODINFO[id].get('tags', [])) == exclusive:
                        tagset.remove(id)
                continue

            # Apply for whole MODINFO
            exclusive = False
            if tagname.startswith('!'):
                exclusive = True
                tagname = tagname[1:]

            for id, info in MODINFO.items():
                if (tagname in info.get('tags', [])) != exclusive:
                    tagset.add(id)
            continue

        if entry.startswith('from:'):
            idset |= form_profile(entry[5:])
            continue

        if entry.startswith('!'):
            modid = entry[1:]
            idset.discard(modid)
            tagset.discard(modid)
            continue

        idset.add(entry)

    return idset | tagset

def with_deps(name: ModId) -> set[ModId]:
    r = { name }
    for d in MODINFO[name].get('deps', []):
        r |= with_deps(d)
    return r

def all_deps(mods: Iterable[ModId]) -> set[ModId]:
    r = { i for i in mods }
    for mod in mods:
        r |= with_deps(mod)
    return r

def dir_mods(target_dir: str) -> set[ModId]:
    r = set()

    for entry in os.listdir(target_dir):
        if not os.path.isfile(os.path.join(target_dir, entry)):
            continue
        if not entry.endswith('.jar'):
            continue

        modid = entry[:-4]
        if modid not in MODINFO:
            raise ProcessingError(f'Unknown mod {modid!r}. Please do record in MODINFO')

        r.add(modid)

    return r

def id2path(id: ModId, target_dir: str) -> str:
    return os.path.join(target_dir, f'{id}.jar')

def id2cache(id: ModId) -> str:
    return os.path.join(CACHE_DIR, f'{id}.jar')

def cmd_profile(profile: str, target_dir: str | None = None):
    if profile not in PROFILES:
        raise ProcessingError(f'Bad frofile name {profile!r}')

    if target_dir is None:
        target_dir = TARGET_DIR

    modset = all_deps(form_profile(profile))
    dirset = dir_mods(target_dir)

    toremove = dirset.difference(modset)
    toadd = modset.difference(dirset)

    actions_left = len(toremove) + len(toadd)
    actions_total = actions_left

    for id in toadd:
        actions_left -= 1
        url = MODINFO[id]['link']
        mpath = id2path(id, target_dir)

        if url.startswith('file://'):
            print(f'\rCopying {url!r} -> {mpath!r}')
            print(f'Actions left: {actions_left + 1}, {100 - actions_left * 100 / actions_total:.0f}%', end='     ')
            shutil.copy(url[7:], mpath)
            continue

        cpath = id2cache(id)
        if os.path.exists(cpath):
            print(f'\rCopying {cpath!r} -> {mpath!r}')
            print(f'Actions left: {actions_left + 1}, {100 - actions_left * 100 / actions_total:.0f}%', end='     ')
            shutil.copy(cpath, mpath)
            continue

        if url.startswith('modrinth://'):
            project, version = url[11:].split('@')
            if not project: project = id
            url = modrinth_file_url(project, version)

        print(f'\rDownloading {url!r} -> {mpath!r}')
        print(f'Actions left: {actions_left + 1}, {100 - actions_left * 100 / actions_total:.0f}%', flush=True, end='     ')

        try:
            with request.urlopen(url) as response, open(mpath, 'wb') as file:
                while True:
                    chunk = response.read(8192)
                    if not chunk: break
                    file.write(chunk)
        except (Exception, KeyboardInterrupt):
            print(f'Removing {mpath!r} due to exception')
            os.remove(mpath)
            raise

        shutil.copy(mpath, cpath)

    for id in toremove:
        actions_left -= 1
        mpath = id2path(id, target_dir)
        print(f'\rRemoving {mpath!r}')
        print(f'Actions left: {actions_left + 1}, {100 - actions_left * 100 / actions_total:.0f}%', flush=True, end='     ')
        os.remove(mpath)



if __name__ == '__main__':
    try:
        if len(sys.argv) < 2:
            raise ProcessingError('Please specify command')

        match sys.argv[1]:
            case 'profile':
                if len(sys.argv) > 4:
                    raise ProcessingError('Too many arguments')
                if len(sys.argv) == 2:
                    raise ProcessingError('Required profile name')
                cmd_profile(
                    sys.argv[2],
                    sys.argv[3] if len(sys.argv) >= 4 else None
                )
            case 'help' | '--help' | '-h':
                print('no help message :)')
            case _:
                raise ProcessingError(f'Unknown command {sys.argv[1]!r}')
    except KeyboardInterrupt:
        pass
    except ProcessingError as e:
        print('\033[31m' + e.args[0], file=sys.stderr)
        sys.exit(1)
