%global blood_version 0.0.29
# Blood binaries carry no debug info rpm can collect.
%global debug_package %{nil}

Name:           adamite-gamepad
Version:        0.1.0
Release:        1%{?dist}
Summary:        Drives niri and Hyprland with a game controller

# The program: AGPL-3.0-only
# Blood's standard library, built into it: MIT (THIRD-PARTY-NOTICES.md covers what it includes)
License:        AGPL-3.0-only AND MIT
URL:            https://github.com/AdamiteLinux/adamite-tools
Source0:        %{url}/archive/gamepad-v%{version}/%{name}-%{version}.tar.gz
# Fedora has no Blood compiler, so this is upstream's build of it.
Source1:        https://github.com/anomalyco/blood/releases/download/v%{blood_version}/blood-%{blood_version}-linux-x86_64.tar.gz
# The same release's source, for its license files.
Source2:        https://github.com/anomalyco/blood/archive/v%{blood_version}/blood-%{blood_version}.tar.gz

ExclusiveArch:  x86_64

BuildRequires:  clang >= 19
BuildRequires:  gcc
BuildRequires:  lld

# R3 opens it.
Requires:       adamite-keyboard
# setsid
Requires:       util-linux-core

%description
Moves the focus and windows, opens the overview and the touch keyboard, and
moves the mouse pointer with a game controller, in niri and Hyprland. Adamite's
image starts it with a user service.

%prep
%autosetup -p1 -n adamite-tools-gamepad-v%{version}
mkdir ../blood-bin ../blood
tar -xzf %{SOURCE1} -C ../blood-bin
tar -xzf %{SOURCE2} -C ../blood --strip-components=1
cp ../blood/LICENSE LICENSE.blood-lang
cp ../blood/THIRD-PARTY-NOTICES.md ../blood/UNICODE-LICENSE.txt .

%build
export HOME=$PWD/../home PATH=$PWD/../blood-bin:$PATH
# Fedora supports CPUs older than Blood's default.
export BLOOD_CPU=generic
cd gamepad
blood test
blood build gamepad.main -o %{name}

%install
install -Dpm755 -t %{buildroot}%{_libexecdir} gamepad/%{name}

%files
%license LICENSE LICENSE.blood-lang THIRD-PARTY-NOTICES.md UNICODE-LICENSE.txt
%{_libexecdir}/%{name}
