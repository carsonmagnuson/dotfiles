vim.opt.relativenumber = true
vim.opt.number = true
vim.opt.clipboard = 'unnamedplus'
-- Inside tmux (including over mosh from the iPad), yank through OSC 52 so the copy lands in the
-- clipboard of whichever terminal is attached. Paste reads nvim's own last yank; for text copied
-- elsewhere use the terminal's paste (Ctrl+Shift+V / Cmd+V).
if vim.env.TMUX then
  local osc52 = require('vim.ui.clipboard.osc52')
  local function paste() return { vim.fn.split(vim.fn.getreg(''), '\n'), vim.fn.getregtype('') } end
  vim.g.clipboard = {
    name = 'OSC 52',
    copy = { ['+'] = osc52.copy('+'), ['*'] = osc52.copy('*') },
    paste = { ['+'] = paste, ['*'] = paste },
  }
end

-- Tab set to two spaces
vim.opt.tabstop = 2
vim.opt.shiftwidth = 2
vim.opt.softtabstop = 2
vim.opt.expandtab = true
