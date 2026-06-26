#!/usr/bin/env python3

import sys
import os
import urllib.request
import urllib.error
import emoji
import re

colorFlag = False
mirrorFlag = False
fileName = ''
args = []
emojiStrs = []

# check if there is no argument or information wanted
def checkArguments(args):
  global colorFlag
  global mirrorFlag
  if args == [] or args[0] == '-h' or args[0] == '--help' :
    print('''Usage: pyem2a <string> [<string> ...]\n\nEach string can contain zero or more raw UTF-8 emojis or :alias:-styled emoji escape sequences.\nOptional the argument --color can be used to get colored emojis\nOptional the argument --mirror can be used to get mirrored emojies''')
    sys.exit()
  if '--color' in args:
    colorFlag = True
    args.remove('--color')
  if '--mirror' in args:
    mirrorFlag = True
    args.remove('--mirror')

def getUnicode(arg):
  pattern = re.compile('^:.*:$')
  if pattern.match(arg):
    emojiStr = emoji.emojize(arg, language="alias")
  else:
    emojiStr = arg
  if not emojiStr:
    print(f'Error: {arg} is not recognized as an emoji.')
    sys.exit(1)
  emojiStrs.append(emojiStr)
  # An emoji can span several codepoints (e.g. base char + U+FE0F variation
  # selector), so join every codepoint with '-' rather than calling ord().
  return '-'.join('{:x}'.format(ord(c)) for c in emojiStr)


# Extract emojis into images/ if we haven't already done so
def extractEmojis(unicode):
  global fileName
  # The CDN's filenames are inconsistent about the trailing variation
  # selector, so try the full codepoint sequence first, then a version with
  # the trailing '-fe0f' stripped.
  candidates = [unicode]
  if unicode.endswith('-fe0f'):
    candidates.append(unicode[:-len('-fe0f')])
  for candidate in candidates:
    fileName = f'./images/{candidate}.png'
    if os.path.exists(fileName):
      return
    url = f'https://emoji.aranja.com/static/emoji-data/img-apple-160/{candidate}.png'
    try:
      urllib.request.urlretrieve(url, fileName)
      return
    except urllib.error.HTTPError:
      # remove the empty file urlretrieve may have left behind, then fall back
      if os.path.exists(fileName):
        os.remove(fileName)
  print(f'Error: no emoji image found for U+{unicode.upper()}.')
  sys.exit(1)


def createImageFolder():
  if not os.path.exists("./images"):
    os.makedirs("images")

def emojis2Ascii():
  if colorFlag:
    command = f'jp2a --background=light --colors --size=80x38 {fileName}'
  else:
    command = f'jp2a --background=light --size=80x38 {fileName}'
  if mirrorFlag:
    command += ' -x'
  result = os.popen(command)
  asciiEmoji = result.read()
  return asciiEmoji

if __name__ == "__main__":
  args = sys.argv[1:]
  checkArguments(args)
  createImageFolder()

  asciiEmojis = []
  for arg in args:
    unicode = getUnicode(arg)
    extractEmojis(unicode)
    asciiEmojis.append(emojis2Ascii())

  for i in range(len(args)):
    print('\n\n')
    print(emojiStrs[i])
    print('\n\n')
    print(asciiEmojis[i])
    print('\n\n')