#!/bin/zsh
# publish.sh MESSAGEFILE [--push] : the public page, https://michaellomuscio.github.io/biltmore-house-model/
# Builds it from the packed house in out/all, searches it for anything private (tools/site.mjs stops if it finds something) and makes ONE commit of it, in a repository of its own so that this one stays small.
# In a copy of your own set REPO here and HOME and CODE in tools/site.mjs to your own addresses.
# With --push the commit replaces the branch gh-pages on GitHub, which shows it a minute or two later.
cd "$(dirname "$0")/.." || exit 1
D=d6 # folder of the house data; a new name whenever the packed house has changed, so that page and data change together
REPO=https://github.com/michaellomuscio/biltmore-house-model.git
[ -f "$1" ] || { echo "first argument: a file with the commit message"; exit 1 }; M=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
zsh tools/app.sh all && node tools/site.mjs all $D || exit 1
G=$PWD/out/site.git; [ -d "$G" ] || git init -q --bare "$G" || exit 1
cd out/all/site || exit 1; export GIT_DIR=$G GIT_WORK_TREE=$PWD GIT_INDEX_FILE=$G/page.index; git config core.bare false; git config http.postBuffer 209715200
git add -A . && T=$(git write-tree) && C=$(git commit-tree "$T" -F "$M") && git update-ref refs/heads/gh-pages "$C" || exit 1
n=$(git ls-tree -r --name-only "$C" | wc -l | tr -d ' '); k=$(find . -type f | wc -l | tr -d ' '); [ "$n" = "$k" ] || { echo "!! $n files in the commit, $k in the folder"; exit 1 }; echo "commit $C with $n files"
if [ "$2" = "--push" ]; then git push --force "$REPO" refs/heads/gh-pages:refs/heads/gh-pages || exit 1; echo "pushed"; else echo "not pushed (add --push)"; fi
