-- harpoon 2 (the old master branch uses the BufModifiedSet event, which nvim 0.13 removed, so its menu errored).
-- Same keys as before.
return {
	"ThePrimeagen/harpoon",
	branch = "harpoon2",
	dependencies = {
		"nvim-lua/plenary.nvim",
	},
	config = function()
		local harpoon = require("harpoon")
		harpoon:setup()

		local map = function(lhs, fn, desc)
			vim.keymap.set("n", lhs, fn, { desc = desc })
		end

		map("<leader>hh", function() harpoon:list():add() end, "Harpoon: mark file")
		map("<leader>hm", function() harpoon.ui:toggle_quick_menu(harpoon:list()) end, "Harpoon: menu")
		map("<leader>hn", function() harpoon:list():next() end, "Harpoon: next mark")
		map("<leader>hp", function() harpoon:list():prev() end, "Harpoon: previous mark")
		map("<leader>ha", function() harpoon:list():select(1) end, "Harpoon: mark 1")
		map("<leader>hs", function() harpoon:list():select(2) end, "Harpoon: mark 2")
		map("<leader>hd", function() harpoon:list():select(3) end, "Harpoon: mark 3")
	end,
}
