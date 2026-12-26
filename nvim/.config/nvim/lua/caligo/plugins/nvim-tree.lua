return {
  "nvim-tree/nvim-tree.lua",
  dependencies = {
    "nvim-tree/nvim-web-devicons"
  },
  config = function()
    -- disable netrw at the very start of your init.lua
    vim.g.loaded_netrw = 1
    vim.g.loaded_netrwPlugin = 1

    -- set termguicolors to enable highlight groups
    vim.opt.termguicolors = true

    -- defaults, except Ctrl+k: nvim-tree maps it to "Info" in its own buffer, which blocked
    -- vim-tmux-navigator from moving up out of the tree. Info moves to "i" (unused by nvim-tree).
    require("nvim-tree").setup({
      on_attach = function(bufnr)
        local api = require("nvim-tree.api")
        api.config.mappings.default_on_attach(bufnr)
        local opts = { buffer = bufnr, noremap = true, silent = true, nowait = true }
        vim.keymap.set("n", "<C-k>", "<cmd>TmuxNavigateUp<CR>", opts)
        vim.keymap.set("n", "i", api.node.show_info_popup, vim.tbl_extend("force", opts, { desc = "nvim-tree: Info" }))
      end,
    })
    
    -- set keymaps for when nvim-tree loads
    local keymap = vim.keymap -- conciseness, apparently
    -- keymap.set("n", "<leader>pv", "<cmd>NvimTreeToggle<CR>") -- not actually useful tbh
    keymap.set("n", "<leader>pv", "<cmd>NvimTreeFindFileToggle<CR>")
    keymap.set("n", "<leader>pr", "<cmd>NvimTreeRefresh<CR>")
  end,
}
