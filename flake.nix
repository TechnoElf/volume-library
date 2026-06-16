{
  description = "volume-library";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.05";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs {
          inherit system;
          config = {};
        };

        python = pkgs.python313;

        pythonEnv = python.withPackages (ps: with ps; [
          numpy
          scipy
        ]);

        v3 = pkgs.stdenv.mkDerivation rec {
          pname = "v3";
          version = "0.5.2";
          src = pkgs.fetchsvn {
            url = "svn://svn.code.sf.net/p/volren/code/";
            rev = "1170";
            hash = "sha256-Qdauk3vElPMBcJKzcVW25W1+xmOJ7lNLTTl0HTWWfeE=";
          };
          sourceRoot = "${src.name}/viewer";
          nativeBuildInputs = [ pkgs.cmake ];
          buildInputs = [ pkgs.libGL pkgs.libGLU pkgs.libglut ];
          cmakeFlags = [
            "-DBUILD_VIEWER_APPS=OFF"
          ];
        };
      in
      {
        devShells.default = pkgs.mkShell {
          buildInputs = with pkgs; [
            pythonEnv
            v3
          ];
        };
      }
    );
}
