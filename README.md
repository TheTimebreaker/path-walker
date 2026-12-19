Very simple frontend that allows iterating directory contents for files and/or directories contained in any given directory.

Uses `Everything Search CLI` if available and falls back to other, slower methods if that's not installed.
^ (this is the main reason i made this btw)

Keep in mind that using `Everything` here is subject of all the limitations that apply to it (e.g. no junction traversal).