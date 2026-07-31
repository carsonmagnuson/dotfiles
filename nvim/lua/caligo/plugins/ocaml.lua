return {
  "tarides/ocaml.nvim",
  ft = { "ocaml", "ocaml_interface", "dune" },
  config = function()
    require("ocaml").setup()
  end,
}
