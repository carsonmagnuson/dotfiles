# Lines configured by zsh-newuser-install
HISTFILE=~/.histfile
HISTSIZE=50000
SAVEHIST=50000
setopt share_history hist_ignore_all_dups hist_reduce_blanks inc_append_history
setopt autocd notify
bindkey -v
# End of lines configured by zsh-newuser-install
# The following lines were added by compinstall
zstyle :compinstall filename "$HOME/.zshrc"
alias ls='ls --color=auto'
alias ip='ip -color=auto'
alias grep='grep --color=auto' 
alias diff='diff --color=auto'
alias yeet='yay'
alias ree='cd ~/Documents/Pieces/bulky-problem/'
alias projects='cd ~/Documents/Projects'
alias papers='cd ~/Documents/Papers'
alias dotfiles='cd ~/Documents/Msc/dotfiles'


# fzf config
source /usr/share/fzf/key-bindings.zsh
source /usr/share/fzf/completion.zsh


autoload -Uz compinit
compinit
# End of lines added by compinstall
#

eval "$(direnv hook zsh)"

export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"  # This loads nvm
[ -s "$NVM_DIR/bash_completion" ] && \. "$NVM_DIR/bash_completion"  # This loads nvm bash_completion


# BEGIN opam configuration
# This is useful if you're using opam as it adds:
#   - the correct directories to the PATH
#   - auto-completion for the opam binary
# This section can be safely removed at any time if needed.
[[ ! -r "$HOME/.opam/opam-init/init.zsh" ]] || source "$HOME/.opam/opam-init/init.zsh" > /dev/null 2> /dev/null
# END opam configuration

# ── rice ──────────────────────────────────────────────────────────
export PATH="$HOME/.local/bin:$PATH"
export BAT_THEME="Catppuccin Macchiato"
export FZF_DEFAULT_OPTS=" \
  --color=bg+:#363A4F,bg:-1,spinner:#F4DBD6,hl:#ED8796 \
  --color=fg:#CAD3F5,header:#ED8796,info:#C6A0F6,pointer:#F4DBD6 \
  --color=marker:#B7BDF8,fg+:#CAD3F5,prompt:#C6A0F6,hl+:#ED8796 \
  --color=border:#494D64 --border=rounded --layout=reverse --height=50%"
# the active `rice` theme's fzf colours (overrides the Macchiato defaults above)
[ -r ~/.local/state/rice/fzf.zsh ] && source ~/.local/state/rice/fzf.zsh
KEYTIMEOUT=1
zstyle ':completion:*' menu select
zstyle ':completion:*' matcher-list 'm:{a-z}={A-Z}'
command -v eza >/dev/null && {
  alias ls='eza --icons --group-directories-first'
  alias ll='eza -la --icons --git --group-directories-first'
  alias lt='eza --tree --level=2 --icons'
}
command -v bat >/dev/null && alias cat='bat --paging=never --style=plain'
command -v fastfetch >/dev/null && alias neofetch='fastfetch'
command -v zoxide >/dev/null && eval "$(zoxide init zsh)"
[ -r /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh ] && source /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh
bindkey '^ ' autosuggest-accept
command -v starship >/dev/null && eval "$(starship init zsh)"
# y: yazi file manager, cd to its directory on quit
function y() {
  local tmp="$(mktemp -t yazi-cwd.XXXXXX)" cwd
  yazi "$@" --cwd-file="$tmp"
  cwd="$(<"$tmp")"; [ -n "$cwd" ] && [ "$cwd" != "$PWD" ] && builtin cd -- "$cwd"
  rm -f -- "$tmp"
}
alias lg='lazygit'
# tmux panes opened over SSH (iPad) have no DISPLAY/WAYLAND_DISPLAY, and after a Hyprland restart the old
# HYPRLAND_INSTANCE_SIGNATURE goes stale. Before each prompt inside tmux, point them at the live desktop.
_desktop_env() {
  local rt=${XDG_RUNTIME_DIR:-/run/user/$UID} sock x
  if [[ -z $WAYLAND_DISPLAY || ! -S $rt/$WAYLAND_DISPLAY ]]; then
    sock=( $rt/wayland-<->(N=om[1]) ); [[ -n $sock ]] && export WAYLAND_DISPLAY=${sock:t}
  fi
  if [[ -z $DISPLAY || ! -O /tmp/.X11-unix/X${${DISPLAY#:}%%.*} ]]; then
    x=( /tmp/.X11-unix/X<->(N=U) ); [[ -n $x ]] && export DISPLAY=:${x[-1]:t:s/X/}
  fi
  if [[ -z $HYPRLAND_INSTANCE_SIGNATURE || ! -d $rt/hypr/$HYPRLAND_INSTANCE_SIGNATURE ]]; then
    for sock in $rt/hypr/*/.socket.sock(N=om); do
      export HYPRLAND_INSTANCE_SIGNATURE=${sock:h:t}; break
    done
  fi
}
[[ -n $TMUX ]] && { autoload -Uz add-zsh-hook; add-zsh-hook precmd _desktop_env; }
# Warn if the tmux boot service has been disabled (its link has vanished twice; then tmux won't start
# after a reboot or power cut). Checks a file, no systemctl call, so it costs nothing per shell.
[[ -e ~/.config/systemd/user/default.target.wants/tmux.service ]] ||
  print -P "%F{yellow}warning:%f tmux.service is not enabled, so tmux won't start at boot. Fix: %Bcd ~/Documents/Msc/dotfiles && stow -R tmux && systemctl --user daemon-reload && systemctl --user enable tmux.service%b"

# syntax highlighting must be sourced last
[ -r /usr/share/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh ] && source /usr/share/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
