{
  description = "red's dotfiles: test environment (nix develop -c pytest)";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
    in {
      devShells.${system}.default = pkgs.mkShell {
        packages = [
          (pkgs.python3.withPackages (ps: [ ps.pytest ps.python-dateutil ps.pillow ]))
          pkgs.shellcheck
          pkgs.stow
          pkgs.git
          pkgs.procps   # pgrep/pkill for the visualizer tests
          pkgs.util-linux   # flock, setsid
        ];
        PYTHONDONTWRITEBYTECODE = "1";   # keep __pycache__ out of the stowed folders
      };
    };
}
