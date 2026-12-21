---
title: Shell completions
description: Turn on tab completion for zan commands and options in Bash, Zsh, Fish, Elvish and PowerShell.
status: available
---
`zan generate-shell-completion` writes a completion script for your shell to stdout. The script completes the commands, the options and the values of options such as `--color`.

The script lists all commands, also the commands that are not available yet.

## Bash

```sh
mkdir -p ~/.local/share/bash-completion/completions
zan generate-shell-completion bash > ~/.local/share/bash-completion/completions/zan
```

This needs the `bash-completion` package. Open a new shell after you write the file.

## Zsh

```sh
mkdir -p ~/.zfunc
zan generate-shell-completion zsh > ~/.zfunc/_zan
```

Add these lines to `~/.zshrc`, before any other `compinit` line:

```sh
fpath=(~/.zfunc $fpath)
autoload -Uz compinit && compinit
```

## Fish

```sh
zan generate-shell-completion fish > ~/.config/fish/completions/zan.fish
```

## Elvish

```sh
zan generate-shell-completion elvish > ~/.config/elvish/lib/zan.elv
```

Add `use zan` to `~/.config/elvish/rc.elv`.

## PowerShell

```ps1
zan generate-shell-completion powershell >> $PROFILE
```

## Update the script

The completions come from the zan binary. Write the script again after you update zan, so that new commands and options complete.
