Name:           hyprlauncher
Version:        0.1.7
Release:        2%{?dist}
Summary:        Launcher and picker for Hyprland
License:        BSD-3-Clause
URL:            https://github.com/hyprwm/hyprlauncher
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(hyprlang)
BuildRequires:  pkgconfig(hyprtoolkit)
BuildRequires:  pkgconfig(hyprutils) >= 0.14.1
BuildRequires:  pkgconfig(hyprwire)
BuildRequires:  pkgconfig(hyprwire-scanner)
BuildRequires:  pkgconfig(icu-uc)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libqalculate)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pkgconfig(xkbcommon)

# Unicode, font and calculator results are copied with wl-copy.
Requires:       wl-clipboard

%description
An app launcher and picker written in hyprtoolkit, with finders for desktop
apps, Unicode characters, fonts and math (through libqalculate).

%prep
%autosetup -p1

%build
%cmake -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
%cmake_build

%install
%cmake_install

%files
%license LICENSE
%{_bindir}/%{name}
