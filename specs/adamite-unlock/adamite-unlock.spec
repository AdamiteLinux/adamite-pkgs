%global blood_version 0.0.29
# Blood binaries carry no debug info rpm can collect.
%global debug_package %{nil}

Name:           adamite-unlock
Version:        0.1.1
Release:        1%{?dist}
Summary:        Unlocks the disk at startup with touch, a mouse or a game controller

# The program: AGPL-3.0-only
# Blood's standard library, built into it: MIT (THIRD-PARTY-NOTICES.md covers what it includes)
License:        AGPL-3.0-only AND MIT
URL:            https://github.com/AdamiteLinux/adamite-tools
Source0:        %{url}/archive/unlock-v%{version}/%{name}-%{version}.tar.gz
# Fedora has no Blood compiler, so this is upstream's build of it.
Source1:        https://github.com/anomalyco/blood/releases/download/v%{blood_version}/blood-%{blood_version}-linux-x86_64.tar.gz
# The same release's source, for its license files.
Source2:        https://github.com/anomalyco/blood/archive/v%{blood_version}/blood-%{blood_version}.tar.gz

ExclusiveArch:  x86_64

BuildRequires:  clang >= 19
BuildRequires:  gcc
BuildRequires:  lld
BuildRequires:  freetype-devel
BuildRequires:  libdrm-devel
# The keyboard package it uses links it.
BuildRequires:  wayland-devel

# Its text.
Requires:       adwaita-sans-fonts
Requires:       dracut

%description
Asks for disk passwords at startup with a touch keyboard, drawn straight to the
screen, which also takes a mouse, a game controller or a keyboard. It answers systemd's
password requests. It's only in an initramfs whose dracut configuration adds the
adamite-unlock module.

%prep
%autosetup -p1 -n adamite-tools-unlock-v%{version}
mkdir ../blood-bin ../blood
tar -xzf %{SOURCE1} -C ../blood-bin
tar -xzf %{SOURCE2} -C ../blood --strip-components=1
cp ../blood/LICENSE LICENSE.blood-lang
cp ../blood/THIRD-PARTY-NOTICES.md ../blood/UNICODE-LICENSE.txt .

%build
export HOME=$PWD/../home PATH=$PWD/../blood-bin:$PATH
# Fedora supports CPUs older than Blood's default.
export BLOOD_CPU=generic
unlock/build.sh

%install
install -Dpm755 -t %{buildroot}%{_bindir} unlock/%{name}
install -d %{buildroot}%{_prefix}/lib/dracut/modules.d
cp -r unlock/dracut/70%{name} %{buildroot}%{_prefix}/lib/dracut/modules.d/

%files
%license LICENSE LICENSE.blood-lang THIRD-PARTY-NOTICES.md UNICODE-LICENSE.txt
%{_bindir}/%{name}
%{_prefix}/lib/dracut/modules.d/70%{name}/
