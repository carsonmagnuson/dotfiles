-- Commenting is built into nvim (0.10+): gcc = line, gc{motion} / visual gc = range.
-- Comment.nvim was removed: unmaintained, and on nvim 0.12 it crashed ("[Comment.nvim] nil")
-- whenever a filetype had no treesitter parser.
-- This plugin makes the built-in gc use the right comment style inside JSX/TSX/Svelte etc.
return {
  "JoosepAlviste/nvim-ts-context-commentstring",
  event = { "BufReadPre", "BufNewFile" },
  opts = { enable_autocmd = false },
}
