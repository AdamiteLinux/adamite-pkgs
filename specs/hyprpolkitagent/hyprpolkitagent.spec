Name:           hyprpolkitagent
Version:        0.2.0
Release:        2%{?dist}
Summary:        Polkit authentication agent for Hyprland
License:        BSD-3-Clause
URL:            https://github.com/hyprwm/hyprpolkitagent
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(hyprgraphics)
BuildRequires:  pkgconfig(hyprlang)
BuildRequires:  pkgconfig(hyprtoolkit)
BuildRequires:  pkgconfig(hyprutils)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pkgconfig(sdbus-c++) >= 2

Requires:       polkit

%description
A polkit authentication agent written in hyprtoolkit. Its user service starts
with any graphical session once enabled (systemctl --user enable
hyprpolkitagent), so only enable it where no other agent runs.

%prep
%autosetup -p1
# Bundled git submodule; sdbus-c++ comes from Fedora instead.
rm -rf subprojects

%build
%cmake -DCMAKE_BUILD_TYPE=Release
%cmake_build

%install
%cmake_install

%post
%systemd_user_post %{name}.service

%preun
%systemd_user_preun %{name}.service

%files
%license LICENSE
%{_libexecdir}/%{name}
%{_userunitdir}/%{name}.service
%{_datadir}/dbus-1/services/org.hyprland.%{name}.service
