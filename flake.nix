{
  inputs = {
    nixpkgs = {
      url = "https://channels.nixos.org/nixos-unstable/nixexprs.tar.zst";
    };
  };

  outputs =
    {
      self,
      nixpkgs,
    }:
    let
      pkgs = import nixpkgs {
        system = "x86_64-linux";
      };
    in
    {
      packages = {
        x86_64-linux = {
          default = pkgs.stdenv.mkDerivation {
            pname = "bt-send";
            version = "1";
            src = ./.;
            nativeBuildInputs = with pkgs; [
              makeWrapper
              wrapGAppsHook3
              gobject-introspection
            ];
            dontBuild = true;
            dontWrapGApps = true;
            installPhase = ''
              mkdir -p $out/share/bt-send
              cp -r . $out/share/bt-send
            '';
            postFixup = ''
              makeWrapper ${pkgs.python3}/bin/python $out/bin/bt-send \
                --add-flags $out/share/bt-send/send.py \
                "''${gappsWrapperArgs[@]}"
            '';
            meta = {
              mainProgram = "bt-send";
            };
          };
        };
      };
    };
}
