%global glaze_version 7.2.0
%global upstream_commit 11cbc6c577b84ffb1edf4df3fc5b6128c3ae6947

Name:           hyprland
Version:        0.57.2
Release:        3%{?dist}
Summary:        Dynamic tiling Wayland compositor that doesn't sacrifice on its looks

# hyprland: BSD-3-Clause
# subprojects/udis86: BSD-2-Clause
# glaze (header-only, compiled in): MIT
# protocols/kde-server-decoration.xml: LGPL-2.1-or-later
# protocols/wlr-*.xml: HPND-sell-variant
License:        BSD-3-Clause AND BSD-2-Clause AND MIT AND LGPL-2.1-or-later AND HPND-sell-variant
URL:            https://github.com/hyprwm/Hyprland
Source0:        %{url}/releases/download/v%{version}/source-v%{version}.tar.gz
# Hyprland's CMake fetches glaze from git at build time; ship the release instead.
Source1:        https://github.com/stephenberry/glaze/archive/v%{glaze_version}/glaze-%{glaze_version}.tar.gz
Patch0:         hyprpm-packaged-headers.patch

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  python3
BuildRequires:  cmake(glslang)
BuildRequires:  pkgconfig(aquamarine) >= 0.15.0
BuildRequires:  pkgconfig(cairo)
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(glesv2)
BuildRequires:  pkgconfig(hyprcursor) >= 0.1.7
BuildRequires:  pkgconfig(hyprgraphics) >= 0.5.1
BuildRequires:  pkgconfig(hyprland-protocols) >= 0.8.0
BuildRequires:  pkgconfig(hyprlang) >= 0.6.7
BuildRequires:  pkgconfig(hyprutils) >= 0.14.3
BuildRequires:  pkgconfig(hyprwayland-scanner) >= 0.4.6
BuildRequires:  pkgconfig(hyprwire)
BuildRequires:  pkgconfig(hyprwire-scanner)
BuildRequires:  pkgconfig(lcms2)
BuildRequires:  pkgconfig(libcanberra)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libeis-1.0)
BuildRequires:  pkgconfig(libinput) >= 1.29
BuildRequires:  pkgconfig(lua) >= 5.5
BuildRequires:  pkgconfig(muparser)
BuildRequires:  pkgconfig(pango)
BuildRequires:  pkgconfig(pangocairo)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pkgconfig(re2)
BuildRequires:  pkgconfig(readline)
BuildRequires:  pkgconfig(tomlplusplus)
BuildRequires:  pkgconfig(uuid)
BuildRequires:  pkgconfig(wayland-protocols) >= 1.49
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  pkgconfig(wayland-server) >= 1.22.91
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(xcb-composite)
BuildRequires:  pkgconfig(xcb-errors)
BuildRequires:  pkgconfig(xcb-icccm)
BuildRequires:  pkgconfig(xcb-render)
BuildRequires:  pkgconfig(xcb-res)
BuildRequires:  pkgconfig(xcb-xfixes)
BuildRequires:  pkgconfig(xcursor)
BuildRequires:  pkgconfig(xkbcommon) >= 1.11.0

# The bundled udis86 is a modified fork, so the Fedora package can't replace it.
Provides:       bundled(udis86) = 1.7.2
Provides:       bundled(glaze) = %{glaze_version}

Requires:       xorg-x11-server-Xwayland%{?_isa}

%description
Hyprland is a dynamic tiling Wayland compositor that doesn't sacrifice
on its looks. It supports multiple layouts, fancy effects, has a
very flexible IPC model allowing for a lot of customization and more.

This build leaves out the UWSM session and default wallpapers.

%package -n     hyprpm
Summary:        Hyprland plugin manager
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       git-core

%description -n hyprpm
Hyprland's plugin manager. Plugins build in the "fedora" Space, as your user,
against the matching adamite-hyprland-plugin-sdk staged in ~/HyprpmBuilds,
instead of headers downloaded and installed as root.

%package -n     adamite-hyprland-plugin-sdk
Summary:        Headers and build tools for plugins for this exact Hyprland build
# A build Space needs no compositor, but one installed alongside must match.
Requires:       (%{name}%{?_isa} = %{version}-%{release} if %{name}%{?_isa})
Requires:       cmake
Requires:       gcc-c++
Requires:       make
Requires:       pkgconf-pkg-config
# Plugins use some headers beyond the libraries declared in hyprland.pc.
# render/ShaderLoader.hpp, pulled in by render/OpenGL.hpp, includes glslang.
Requires:       cmake(glslang)
Requires:       pkgconfig(hyprwire)
Requires:       pkgconfig(libudev)
Requires:       pkgconfig(lua)
Requires:       pkgconfig(pangocairo)
Requires:       pkgconfig(pixman-1)

%description -n adamite-hyprland-plugin-sdk
Hyprland plugin headers, hyprland.pc and build tools from the same build as
the compositor. hyprland-version.json records that build's commit and ABI hash,
to compare with the compositor that will load the plugins.

%prep
%autosetup -n %{name}-source -p1 -a1
rm -rf subprojects/tracy
cp -p subprojects/udis86/LICENSE LICENSE-udis86
cp -p glaze-%{glaze_version}/LICENSE LICENSE-glaze

%build
# Use the upstream release commit for Hyprland's ABI and plugin commit pins.
export GIT_COMMIT_HASH=%{upstream_commit} GIT_BRANCH=v%{version} GIT_TAG=v%{version}
%cmake \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_DISABLE_FIND_PACKAGE_Git=ON \
    -DNO_UWSM=ON \
    -DFETCHCONTENT_FULLY_DISCONNECTED=ON \
    -DFETCHCONTENT_SOURCE_DIR_GLAZE=$PWD/glaze-%{glaze_version}
%cmake_build

%install
%cmake_install
# CMake puts the user unit under the lib64 dir; systemd looks in /usr/lib.
mkdir -p %{buildroot}%{_userunitdir}
mv %{buildroot}%{_libdir}/systemd/user/hyprland-session.target %{buildroot}%{_userunitdir}/
rm -rf %{buildroot}%{_libdir}/systemd
# Leave the pinned Glaze copy private to this build.
rm -rf %{buildroot}%{_includedir}/glaze \
       %{buildroot}%{_datadir}/glaze %{buildroot}%{_libdir}/cmake
# The 48 MB of default wallpapers. Hyprland falls back to a plain background,
# and shells like Noctalia draw their own.
rm -f %{buildroot}%{_datadir}/hypr/wall*.png
# The SDK's build identity, as the compositor reports it to hyprpm.
mkdir -p %{buildroot}%{_datadir}/adamite-hyprland-plugin-sdk
%{buildroot}%{_bindir}/Hyprland --version-json \
    > %{buildroot}%{_datadir}/adamite-hyprland-plugin-sdk/hyprland-version.json

%files
%license LICENSE LICENSE-udis86 LICENSE-glaze
%{_bindir}/Hyprland
%{_bindir}/hyprland
%{_bindir}/hyprctl
%{_bindir}/start-hyprland
%{_datadir}/hypr/
%{_datadir}/wayland-sessions/%{name}.desktop
%{_datadir}/xdg-desktop-portal/%{name}-portals.conf
%{_userunitdir}/hyprland-session.target
%{_mandir}/man1/hyprctl.1*
%{_mandir}/man1/Hyprland.1*

%files -n hyprpm
%license LICENSE LICENSE-glaze
%{_bindir}/hyprpm
%{_datadir}/bash-completion/completions/hyprpm
%{_datadir}/fish/vendor_completions.d/hyprpm.fish
%{_datadir}/zsh/site-functions/_hyprpm

%files -n adamite-hyprland-plugin-sdk
%license LICENSE
%{_includedir}/hyprland/
%{_datadir}/pkgconfig/hyprland.pc
%{_datadir}/adamite-hyprland-plugin-sdk/
