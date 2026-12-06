#! /bin/sh

if [ -z "$1" ]; then
    echo "Usage: ./$(basename "$0") <version>"
    exit 1
fi

VERSION="$1"
INFILE="
INSTALL \
README.md \
slackbuild/pytrash.info \
slackbuild/pytrash.SlackBuild_SBo \
slackbuild/pytrash.SlackBuild \
"

for FILE in ${INFILE}; do
    sed -i "s/[0-9]\\.[0-9]\\.[0-9]/${VERSION}/g" "${FILE}"
done
