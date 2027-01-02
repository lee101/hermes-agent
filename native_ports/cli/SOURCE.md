# Jojo native CLI - offline source preview

This is the read-only Mojo subset of Jojo, not the interactive agent. Linux
x86-64, tested with Mojo 1.2.0.dev2026100805. Build in this directory:

```sh
mojo build main.mojo -o jojo-native
./jojo-native replay --completion completion.sse
./jojo-native replay --http --finish-reason error --retry provider.http
./jojo-native request chat.invalid 443 /v1/chat/completions offline hello
python3 -I completion_cases.py
```

Expect "Hello Jojo!", a 37-second retry decision (no sleep), and a
synthetic POST (not sent). Python 3.10+ is only needed for the optional
test harness. It compares the executable with frozen outputs from the
Hermes RelayChatAccumulator in the Jojo checkout, not a live provider.
It does not sandbox the executable. The full checkout separately tests
against the Python implementation under Linux Landlock.

Use synthetic inputs only. Arguments and output are visible, including
reasoning and tool arguments. Never execute replayed tool calls. Replay
accepts 1-64 ordered files, 1 MiB total, 262144 decoded SSE code points,
8192 lines. Optional --http requires an uncompressed HTTP/1.1 response
with Content-Length or plain chunked transfer. Completion reads the first
choice, stops at [DONE] or EOF, and requires at least one choice. EOF
can produce partial results. It rejects provider error events, non-2xx
HTTP status, malformed JSON and unsupported argument encodings. Use
string arguments for floating-point JSON; decoded containers support
unique keys and integer numbers. Tool indices are nonnegative and at
most nine digits. This is not live transport, streaming UI, or tool execution.

Jojo adapts Hermes Agent (Nous Research, MIT; see LICENSE). Included
mojo-ujson at 1b4139a9fc797cea4440e3293afcdae445dfe7af is MIT (LICENSE.ujson).
The httpcore, httpx and websockets helper ports include their respective
upstream license notices in their folders.
