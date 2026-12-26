return {
  "mfussenegger/nvim-lint",
  lazy = true,
  event = { "BufReadPre", "BufNewFile" }, -- to disable, comment this out
  config = function()
    local lint = require("lint")

    lint.linters_by_ft = {
      javascript = { "eslint_d" },
      typescript = { "eslint_d" },
      javascriptreact = { "eslint_d" },
      typescriptreact = { "eslint_d" },
      svelte = { "eslint_d" },
      -- ruff when it's on PATH (e.g. nvim started inside a project's nix shell / venv): it reads the
      -- project's pyproject.toml, so the editor shows exactly what `ruff check` reports. Else pylint.
      python = vim.fn.executable("ruff") == 1 and { "ruff" } or { "pylint" },
    }

    -- Mason's pylint lives in its own venv and can't see a project's packages. When nvim is started
    -- inside a project environment (direnv / nix develop / an activated .venv sets VIRTUAL_ENV),
    -- add that venv's site-packages (site.addsitedir also reads .pth files, i.e. editable installs).
    local pylint = lint.linters.pylint
    local pylint_args = vim.deepcopy(pylint.args)
    pylint.args = vim.list_extend({
      function()
        local venv = os.getenv("VIRTUAL_ENV")
        if not venv then return "--init-hook=pass" end
        return ("--init-hook=import glob, site; [site.addsitedir(p) for p in glob.glob(%q)]")
          :format(venv .. "/lib/python3*/site-packages")
      end,
    }, pylint_args)

    local lint_augroup = vim.api.nvim_create_augroup("lint", { clear = true })

    vim.api.nvim_create_autocmd({ "BufEnter", "BufWritePost", "InsertLeave" }, {
      group = lint_augroup,
      callback = function()
        lint.try_lint()
      end,
    })

    vim.keymap.set("n", "<leader>l", function()
      lint.try_lint()
    end, { desc = "Trigger linting for current file" })
  end,
}
