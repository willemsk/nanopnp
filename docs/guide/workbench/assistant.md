# Assistant

The workbench has an assistant that answers questions about the open project, compares its runs, and
edits its studies and models. It uses a language model from a service that you choose: a commercial
one, your organisation's own, or a program on your own computer. It is off until you set up a
service and switch it on, and nothing is sent before that.

![The workbench with the assistant open at the right of a potential map: a question, the steps that the assistant took, an answer with linked and marked numbers, an edit with its Undo button, and a run that needs approval](../img/workbench-assistant.png)

!!! warning "Wrong answers"
    A language model can be wrong, so check the assistant's answers before you use them. We tested the
    assistant with one model, Claude Sonnet 5.6, on twelve tasks. Another model can do worse.

To let a program such as Claude Code or Codex work on a project instead, see
[AI assistants](../assistants.md).

## Setup

You need the service's address, the name of a model, and usually an API key. The model must support
tool calls, which most services list as *tool use* or *function calling*.

1. Open a project and click *Assistant* in the title bar, or press `Ctrl+Alt+A`.
2. Click *Set up in Settings…*. This opens the section *Assistant* of **Settings**.
3. Enter the address and the model's name, and choose the API format. The full address that requests
   go to appears under the box.
4. Paste the API key, if the service needs one.
5. Read what is sent, and click *Switch on for this project*.

| Service | Address | API format |
|---|---|---|
| OpenAI, and services that follow its format | Often ends in `/v1`, such as `https://api.openai.com/v1` | OpenAI |
| Anthropic | `https://api.anthropic.com` | Anthropic |
| A program on your own computer | Starts with `http://localhost:` and the program's port, and often ends in `/v1` | Usually OpenAI |

The address must start with `https://`, unless the service runs on your own computer. The service may
bill you for each request, and one question can lead to several requests: each time the assistant
reads something, the full conversation goes to the service again.

The setup holds for one project and is stored in your own settings folder. A project that you
receive from someone else is therefore always switched off, and a project that you move or copy
needs a new setup. If you change the address, the assistant stays off until you confirm the new one.

### The key

A key that you paste is held in memory. It is never saved to disk, goes only to the address that you
pasted it for, and is forgotten when you quit nanopnp. *Forget key* removes it earlier.

To avoid pasting it each time, set the environment variable `NANOPNP_ASSISTANT_KEY` before you start
the workbench. This key goes to every address that you switch on. On Linux, other programs that run
under your account can read the variable while the workbench runs.

### A model on your own computer

If the model itself runs on your own computer, nothing that the assistant sends leaves it. The model
needs a context window of at least 32,000 tokens: in our tests with Claude Sonnet 5.6, a single
question about a small project took up to 28,000, and a longer conversation takes more. Many programs
start with a much shorter context and drop the beginning of a longer conversation without a warning,
which removes the instructions first. Set the length in the program that runs the model:

| Program | Context length |
|---|---|
| Ollama | The environment variable `OLLAMA_CONTEXT_LENGTH=32768`, set before you start its server |
| llama.cpp | The option `--ctx-size 32768` of `llama-server` |
| LM Studio | *Context Length*, when you load the model |

The assistant waits up to 10 minutes for each answer. If a slow computer needs longer, use a smaller
model.

### A model on your group's server

If the server has no `https` address, forward its port over SSH. For a service on port 8000 of
`group-server`:

```console
$ ssh -L 8000:localhost:8000 you@group-server
```

Keep this command running, and enter `http://localhost:8000/v1` as the address. The connection
between the two computers is then encrypted.

## Conversations

Type a question and press `Enter`; `Shift+Enter` starts a new line. The answer appears once it is
complete. *Stop* ends it early.

- **Several conversations:** *New conversation* (the plus icon) starts an empty one, and
  *Conversations* (the clock icon) lists the earlier ones, which you can read but not continue.
  Changing the address, the format, or the model also starts a new conversation.
- **Long conversations:** When a conversation is too long for the model, start a new one.
- **Approvals and new answers:** While the assistant is closed, a dot on its button shows that it
  has answered or needs your approval. The dot also shows that it needs your approval while you look
  at *Conversations* or an earlier conversation.
- **Narrow windows:** Below 1360 px, the properties fold while the assistant is open. Below 768 px,
  the assistant is placed under the views.

### Numbers

The assistant's text shows two kinds of numbers:

- **A linked number** is underlined. `nanopnp` wrote it from a stored run or from the project's
  settings. Click it to see the stored value and to open its source. The words *changed since* mean
  that the project now holds another value.
- **A marked number** has a dashed line and a question mark. The model wrote it, so it can be wrong,
  even when it repeats a result. Check it before you use it.

Numbers written out as words are marked in English and Dutch only. In any other language, compare
them with the run yourself.

### Edits, deletions, and solves

| Action | What happens |
|---|---|
| Edit | Applies immediately. A card shows the value before and after. *Undo* on the card takes back the last change; undo later changes first |
| Deletion | Waits for you to click *Delete* or *Keep*. *Undo* can restore the item until you quit nanopnp |
| Solve | Waits for you to click *Approve* or *Decline*, and counts towards the [budget for assistants](../assistants.md#solves) |
| Comparison of two runs | Changes nothing. *Compare in Analysis* adds it to your results, and *Undo* removes it |

An approved solve runs in the queue, also when you close the assistant. The assistant does not notice
when it ends: click *Continue* on its card to let the assistant read the result. You can also answer
a solve in [the dialog and the *Requests* tab](../assistants.md#requests-in-the-workbench).

The assistant works on studies, models, runs, and definitions. It cannot arrange plots, export files,
add input files, rename models, use your personal library, or change settings. Each of its actions
has a line in [the record of actions](../assistants.md#the-record-of-actions), which an exported
project includes.

## Sent data

Each request contains:

- your messages, the assistant's instructions, and its list of actions;
- anything the assistant read from the project: names, settings, results, and file names;
- the full conversation so far.

Structure files, full field data, and the paths of folders are never sent. The workbench replaces
them with a few fixed words.

*Sent data*, under the message box, lists every request of a conversation. Select a request to see
its contents. Underlined text replaces what was left out, and *Copy* copies the exact text that was
sent.

!!! warning "Folder names with spaces"
    If you type the path of a folder in a message, put it in quotation marks. Without them, the last
    words of a folder's name that contains a space can be sent.

Conversations are stored on your computer, in your own settings folder and never in the project,
until you delete them. Deleting a conversation also deletes its list of sent data. It does not delete
what the service has stored, so check the service's terms before you use the assistant with
unpublished structures or results.

*Switch off*, in the same section of **Settings**, stops the assistant for this project. The service
stays set up, and your conversations stay readable.
