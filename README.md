# reverse-engineered Red app API

Reverse engineered the Red app API for bus stop predictions. Current PoC tries
to fetch predictions from all possible API servers, i.e. all the IPs that the
hostname resolves to, simultaneously, every few seconds. This was an attempt to
see whether different servers had different data (they don't seem to).

## Running

Use [mise-en-place](https://mise.jdx.dev/) to manage python and stuff.

Then run `STOP_CODE=PA1 mise start` and watch predictions for bus stop PA1.

## See also
- [xorcl/api-red](https://github.com/xorcl/api-red/), same but for the web API
- [muZk/red-api](https://github.com/muZk/red-api/), same for the web API,
  another implementation
