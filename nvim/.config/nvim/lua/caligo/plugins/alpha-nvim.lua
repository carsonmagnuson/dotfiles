return {
	"goolord/alpha-nvim",
	event = "VimEnter",
	dependencies = { "nvim-tree/nvim-web-devicons" },
	config = function()
		local alpha = require("alpha")
		local dashboard = require("alpha.themes.dashboard")

		-- Set header (Gojo / Domain Expansion: Infinite Void)
		-- title art, kanji and quote come from the active `rice` theme (falls back to Gojo)
		local ok, rice = pcall(dofile, vim.fn.expand("~/.local/state/rice/nvim.lua"))
		if not ok or type(rice) ~= "table" then
			rice = {
				header = {
					"                                          ",
					"   ██████╗   ██████╗       ██╗  ██████╗   ",
					"  ██╔════╝  ██╔═══██╗      ██║ ██╔═══██╗  ",
					"  ██║  ███╗ ██║   ██║      ██║ ██║   ██║  ",
					"  ██║   ██║ ██║   ██║ ██   ██║ ██║   ██║  ",
					"  ╚██████╔╝ ╚██████╔╝ ╚█████╔╝ ╚██████╔╝  ",
					"   ╚═════╝   ╚═════╝   ╚════╝   ╚═════╝   ",
					"                                          ",
				},
				kanji = "領域展開 · 無量空処",
				quote = "Throughout heaven and earth, I alone am the honored one.",
			}
		end
		local header = vim.deepcopy(rice.header)
		local pad = math.max(0, math.floor((vim.fn.strdisplaywidth(header[2]) - vim.fn.strdisplaywidth(rice.kanji)) / 2))
		table.insert(header, string.rep(" ", pad) .. rice.kanji)
		dashboard.section.header.val = header
		-- colours follow the (rice-recoloured) catppuccin palette, also after a live theme switch
		local function alpha_hl()
			local p = require("catppuccin.palettes").get_palette()
			vim.api.nvim_set_hl(0, "AlphaHeader", { fg = p.mauve, bold = true })
			vim.api.nvim_set_hl(0, "AlphaFooter", { fg = p.overlay0, italic = true })
		end
		alpha_hl()
		vim.api.nvim_create_autocmd("ColorScheme", { callback = alpha_hl })
		dashboard.section.header.opts.hl = "AlphaHeader"
		dashboard.section.footer.val = rice.quote
		dashboard.section.footer.opts.hl = "AlphaFooter"

		-- Set menu
		dashboard.section.buttons.val = {
			dashboard.button("a", "  > New File", "<cmd>ene<CR>"),
			dashboard.button("SPC pv", "  > Toggle file Explorer", "<cmd>NvimTreeToggle<CR>"),
			dashboard.button("SPC ff", "󰱼  > Find File", "<cmd>Telescope find_files<CR>"),
			dashboard.button("SPC fs", "  > Find String", "<cmd>Telescope live_grep<CR>"),
			dashboard.button("SPC wr", "󰁯  > Restore Session For Current Directory", "<cmd>SessionRestore<CR>"),
			dashboard.button("q", "  > Quit NVIM", "<cmd>qa<CR>"),
		}

		-- Send config to alpha
		alpha.setup(dashboard.opts)

		-- Disable folding on alpha buffer
		vim.cmd([[autocmd FileType alpha setlocal nofoldenable]])
	end,
}
