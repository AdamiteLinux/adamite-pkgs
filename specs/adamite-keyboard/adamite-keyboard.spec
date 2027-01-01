%global blood_version 0.0.29
%global wgpu_version 29.0.1.1
# Blood binaries carry no debug info rpm can collect.
%global debug_package %{nil}

Name:           adamite-keyboard
Version:        0.2.0
Release:        1%{?dist}
Summary:        On-screen keyboard for touch and game controllers

# The keyboard: AGPL-3.0-only
# Blood's standard library and ui, built into it: MIT (THIRD-PARTY-NOTICES.md covers what they include)
# wgpu-native, built into it: MIT OR Apache-2.0
License:        AGPL-3.0-only AND MIT AND (MIT OR Apache-2.0)
URL:            https://github.com/AdamiteLinux/adamite-tools
Source0:        %{url}/archive/keyboard-v%{version}/%{name}-%{version}.tar.gz
# The rest is the same as in adamite-toolkit.spec, which says why.
Source1:        https://github.com/anomalyco/blood/releases/download/v%{blood_version}/blood-%{blood_version}-linux-x86_64.tar.gz
Source2:        https://github.com/anomalyco/blood/archive/v%{blood_version}/blood-%{blood_version}.tar.gz
Source3:        https://github.com/gfx-rs/wgpu-native/releases/download/v%{wgpu_version}/wgpu-linux-x86_64-release.zip#/wgpu-native-%{wgpu_version}-linux-x86_64.zip
Source4:        https://raw.githubusercontent.com/gfx-rs/wgpu-native/v%{wgpu_version}/LICENSE.MIT#/wgpu-native-LICENSE.MIT
Source5:        https://raw.githubusercontent.com/gfx-rs/wgpu-native/v%{wgpu_version}/LICENSE.APACHE#/wgpu-native-LICENSE.APACHE

ExclusiveArch:  x86_64

BuildRequires:  clang >= 19
BuildRequires:  desktop-file-utils
BuildRequires:  gcc
BuildRequires:  lld
BuildRequires:  unzip
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(harfbuzz)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(xcb-randr)
BuildRequires:  pkgconfig(xkbcommon)

# Loaded at run time, so rpm can't see it.
Requires:       vulkan-loader%{?_isa}
Recommends:     mesa-vulkan-drivers%{?_isa}

%description
The touch keyboard of Adamite's desktops, for niri, Hyprland and others with
layer-shell. It also works with a game controller. Running adamite-keyboard
opens it, and running it again closes it.

%prep
%autosetup -p1 -n adamite-tools-keyboard-v%{version}
# tools/build.sh uses a Blood checkout it finds here, instead of cloning one.
blood=keyboard/blood/target/blood
mkdir -p ../blood-bin ../wgpu $blood
tar -xzf %{SOURCE1} -C ../blood-bin
tar -xzf %{SOURCE2} -C $blood --strip-components=1
unzip -q %{SOURCE3} -d ../wgpu
cp %{SOURCE4} %{SOURCE5} .
cp $blood/LICENSE LICENSE.blood-lang
cp $blood/THIRD-PARTY-NOTICES.md $blood/UNICODE-LICENSE.txt .
# Not with git, which skips the files without an error when this is inside another repository.
patch -d $blood -p1 < keyboard/blood/tools/ui-touch.patch
# Only the static library, so the linker can't pick the shared one.
cp -r ../wgpu/include/webgpu ../wgpu/lib/libwgpu_native.a $blood/pkg/ui/linux/
sed -i 's|"-L/usr/local/lib", "-Wl,-rpath,/usr/local/lib"|"-Llinux"|' $blood/pkg/ui/package.blood

%build
export HOME=$PWD/../home PATH=$PWD/../blood-bin:$PATH
# Fedora supports CPUs older than Blood's default.
export BLOOD_CPU=generic
# Also runs the tests.
keyboard/blood/tools/build.sh

%install
install -Dpm755 -t %{buildroot}%{_bindir} keyboard/blood/%{name}
desktop-file-install --dir=%{buildroot}%{_datadir}/applications keyboard/data/org.adamite.Keyboard.desktop

%files
%license keyboard/LICENSE LICENSE.blood-lang THIRD-PARTY-NOTICES.md UNICODE-LICENSE.txt
%license wgpu-native-LICENSE.MIT wgpu-native-LICENSE.APACHE
%{_bindir}/%{name}
%{_datadir}/applications/org.adamite.Keyboard.desktop
