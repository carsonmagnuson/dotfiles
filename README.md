# Dotfiles

Used on Arch (desktop) and Ubuntu WSL (laptop). Each subfolder is stowed independently.

## Stow

Repo doesn't live directly under `~`, so always pass a target:

```
# dotted files go straight to home
stow -t ~ tmux
stow -t ~ zshrc

# config-dir apps get their own target
stow -t ~/.config/nvim nvim
stow -t ~/.config/kitty kitty
stow -t ~/.config/i3 i3
```

Restow after moving/renaming things: `stow -R -t <target> <folder>`.

## Neovim

Plugins are managed by **lazy.nvim** (not packer anymore), it bootstraps itself on first launch, no manual install. Just open nvim and let it run, then `:Lazy` / `:Mason` to check status.

Install first:

```
# arch
yay -S neovim ripgrep unzip base-devel

# ubuntu wsl (apt's neovim is ancient, don't use it)
sudo add-apt-repository ppa:neovim-ppa/unstable
sudo apt update && sudo apt install neovim ripgrep unzip build-essential
```

Forgetmenots:

- **ripgrep** is required or `<leader>fs` (telescope live_grep) silently does nothing.
- **gcc/build-essential** needed for treesitter to compile parsers.
- **node via nvm** must exist before Mason can install `ts_ls` / prettier. Install nvm first, then open nvim.
- **unzip + wget/curl** -Mason needs them to unpack packages.
- **WSL clipboard**: install `win32yank` (or make sure `clip.exe` is on PATH) or system clipboard yank/paste won't work.
- **OCaml**: `ocamllsp` comes from opam per-switch (`opam install ocaml-lsp-server ocamlformat`), not Mason.
- **Lean**: lean.nvim expects `elan` on PATH; only loads on `.lean` files.
- First launch will error briefly until lazy finishes cloning, restart nvim once and it's fine.

## tmux

Install tpm, then prefix + `I` to install plugins:

```
git clone https://github.com/tmux-plugins/tpm ~/.tmux/plugins/tpm
```

## zshrc

1. Install oh-my-zsh, then powerlevel10k through it (see p10k docs).
2. Fonts: download ttfs from the p10k repo and install them (on WSL install them on the Windows side).
3. Plugins:

```
git clone https://github.com/zsh-users/zsh-autosuggestions ${ZSH_CUSTOM:-~/.oh-my-zsh/custom}/plugins/zsh-autosuggestions
git clone https://github.com/zsh-users/zsh-syntax-highlighting.git ${ZSH_CUSTOM:-~/.oh-my-zsh/custom}/plugins/zsh-syntax-highlighting
```

4. Enable in `.zshrc`: `plugins=(git zsh-autosuggestions zsh-syntax-highlighting web-search)`
5. Install `fzf`.

## i3 (arch only, not WSL)

- Needs picom and a background image.
- Hotkeys assume discord/brave/obsidian/kitty are installed.
