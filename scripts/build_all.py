"""Regenerate every generated page in the right order: python3 scripts/build_all.py

  --podcast  first refresh js/podcast-data.js from the live RSS feed (needs network)
  --book     also rebuild the book reader, EPUB and PDF (needs reportlab and the macOS
             system fonts that build_book.py and build_book_en.py point to)

Without options it uses only files in the repository and runs offline. Every step is
safe to repeat: on an unchanged checkout it leaves no diff. Run `npm test` afterwards.
"""
import subprocess, sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
# Content pages first, then the home page (it reads the podcast data and other pages),
# and the shared header, footer and fonts last, because they are applied to every page.
STEPS = ['build_changelog', 'build_field_notes', 'build_life', 'build_podcast_draft',
         'build_readshot_page', 'build_site_hubs', 'site_navigation']

def run(name):
    print('→', name, flush=True)
    subprocess.run([sys.executable, str(SCRIPTS / f'{name}.py')], check=True, cwd=SCRIPTS.parent)

def main(args):
    unknown = [a for a in args if a not in ('--podcast', '--book')]
    if unknown:
        sys.exit(f'Unknown option: {" ".join(unknown)}\n\n{__doc__}')
    if '--podcast' in args:
        run('update_podcast')
    if '--book' in args:
        run('build_book')
    for step in STEPS:
        run(step)
    print('Done. Now run: npm test')

if __name__ == '__main__':
    main(sys.argv[1:])
