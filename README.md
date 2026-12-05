---
# PyTrash
>###### PyTrash is a CLI trash utility for Slackware Linux
>###### This program is available on [SlackBuilds.org][1]
---
##### Main features:
* move files to the trash
* search the trash
* restore files from the trash
* empty the trash
* display the trash size

##### Build and install:
1. `~# wget https://github.com/MyRequiem/pytrash/archive/1.1.5/pytrash-1.1.5.tar.gz`
2. `~# tar -xvzf pytrash-1.1.5.tar.gz`
3. `~# cd pytrash-1.1.5/slackbuild`
4. `~# ./pytrash.SlackBuild`
5. `~# upgradepkg --install-new --reinstall /tmp/pytrash-1.1.5-*.t?z`

##### Usage: pytrash \<option> [argument ...]
##### -h, --help

Display this help message and exit.

##### -d, --del \<path> [path ...]

Move files or directories to the trash (~/.local/share/Trash/).

##### -f, --find \<pattern>

Search for files and directories in the trash.

##### -r, --restore [pattern]

List files and directories in the trash, allowing you to restore them. If a pattern is specified, only matching items are displayed.

##### -c, --clear

Empty the trash.

##### -s, --size

Display the size of the trash.

[1]: https://slackbuilds.org/repository/15.0/system/pytrash/
