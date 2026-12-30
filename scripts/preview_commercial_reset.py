"""Read-only inventory of local NOVA commercial data before any reset.

This script never deletes or modifies files. It deliberately does not infer
that every document is disposable, and never touches application settings.
"""
from pathlib import Path
from backend.core.storage.app_paths import AppPaths


def inventory(root: Path):
    documents = root / 'documents'
    if not documents.is_dir():
        return []
    result = []
    for path in sorted(documents.rglob('*')):
        if path.is_symlink() or not path.is_file():
            continue
        result.append({'relative': path.relative_to(root).as_posix(), 'bytes': path.stat().st_size})
    return result


def main():
    root = AppPaths().root.resolve()
    files = inventory(root)
    print(f'NOVA data root: {root}')
    print('READ-ONLY INVENTORY; no deletion performed.')
    for item in files:
        print(f"{item['relative']} ({item['bytes']} bytes)")
    print(f'{len(files)} document file(s) found. Preserve config/, logs/ and installation settings.')
    print('Reset is BLOCKED until a verified backup and derived-data inventory exist.')


if __name__ == '__main__':
    main()
