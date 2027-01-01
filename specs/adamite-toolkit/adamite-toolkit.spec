%global blood_version 0.0.29
%global wgpu_version 29.0.1.1
# Blood binaries carry no debug info rpm can collect.
%global debug_package %{nil}

Name:           adamite-toolkit
Version:        0.5.0
Release:        2%{?dist}
Summary:        Command-line toolkit for Adamite

# The toolkit: AGPL-3.0-only
# Blood's standard library and ui, built into it: MIT (THIRD-PARTY-NOTICES.md covers what they include)
# wgpu-native, built into adamite-gui: MIT OR Apache-2.0
License:        AGPL-3.0-only AND MIT AND (MIT OR Apache-2.0)
URL:            https://github.com/AdamiteLinux/adamite-tools
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# Fedora has no Blood compiler, so this is upstream's build of it.
Source1:        https://github.com/anomalyco/blood/releases/download/v%{blood_version}/blood-%{blood_version}-linux-x86_64.tar.gz
# The same release's source, for the ui library adamite-gui is built from.
Source2:        https://github.com/anomalyco/blood/archive/v%{blood_version}/blood-%{blood_version}.tar.gz
# Fedora has no wgpu-native either. Upstream's static library, so nothing extra is needed at run time.
Source3:        https://github.com/gfx-rs/wgpu-native/releases/download/v%{wgpu_version}/wgpu-linux-x86_64-release.zip#/wgpu-native-%{wgpu_version}-linux-x86_64.zip
Source4:        https://raw.githubusercontent.com/gfx-rs/wgpu-native/v%{wgpu_version}/LICENSE.MIT#/wgpu-native-LICENSE.MIT
Source5:        https://raw.githubusercontent.com/gfx-rs/wgpu-native/v%{wgpu_version}/LICENSE.APACHE#/wgpu-native-LICENSE.APACHE
Source6:        adamite-toolkit.desktop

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

# adamite nap turns the monitors off and on with it.
Requires:       swayidle
# Lists the GPUs, for choosing which one a game uses.
Requires:       switcheroo-control

%description
The adamite command: checks and sets up Adamite features. It installs the
Bazaar app store from Flathub, keeps coding agents running with the screen off,
and sets up Hyprland plugins, which hyprpm builds in a Fedora Space so the host
needs no compiler.

%package gui
Summary:        Settings window for the Adamite toolkit
Requires:       %{name}%{?_isa} = %{version}-%{release}
# The window runs the commands that need a terminal in foot.
Requires:       foot
# Loaded at run time, so rpm can't see it.
Requires:       vulkan-loader%{?_isa}
Recommends:     mesa-vulkan-drivers%{?_isa}

%description gui
adamite-gui, a settings window over the adamite command: installs apps and sets
up Hyprland plugins.

%prep
%autosetup -p1 -n adamite-tools-%{version}
# Blood reads every .blood file under the project, so everything else stays beside it, not in it.
mkdir ../blood-bin ../wgpu ../blood
tar -xzf %{SOURCE1} -C ../blood-bin
tar -xzf %{SOURCE2} -C ../blood --strip-components=1
unzip -q %{SOURCE3} -d ../wgpu
# Only the static library, so the linker cannot pick the shared one.
rm ../wgpu/lib/libwgpu_native.so
cp %{SOURCE4} %{SOURCE5} .
cp ../blood/LICENSE LICENSE.blood-lang
cp ../blood/THIRD-PARTY-NOTICES.md ../blood/UNICODE-LICENSE.txt .

%build
export HOME=$PWD/../home PATH=$PWD/../blood-bin:$PATH
# Fedora supports CPUs older than Blood's default.
export BLOOD_CPU=generic
blood build adamite.main -o adamite
blood test
# tools/build-gui.sh uses a Blood checkout it finds here, instead of cloning one.
mkdir -p target
mv ../blood target/blood
# Blood hides CPATH from the C compiler, only lets a package link from its own folder, and ui looks
# for wgpu-native in /usr/local. Put it inside our copy of ui instead, with no rpath.
cp -r ../wgpu/include/webgpu ../wgpu/lib/libwgpu_native.a target/blood/pkg/ui/linux/
sed -i 's|"-L/usr/local/lib", "-Wl,-rpath,/usr/local/lib"|"-Llinux"|' target/blood/pkg/ui/package.blood
tools/build-gui.sh
# ui builds even without what it needs to draw, and then cannot open a window.
if grep -aq 'ui linux: built without' adamite-gui; then exit 1; fi

%install
install -Dpm755 -t %{buildroot}%{_bindir} adamite adamite-gui
desktop-file-install --dir=%{buildroot}%{_datadir}/applications %{SOURCE6}

%files
%license LICENSE LICENSE.blood-lang THIRD-PARTY-NOTICES.md UNICODE-LICENSE.txt
%doc HANDOFF.md
%{_bindir}/adamite

%files gui
%license wgpu-native-LICENSE.MIT wgpu-native-LICENSE.APACHE
%{_bindir}/adamite-gui
%{_datadir}/applications/adamite-toolkit.desktop
