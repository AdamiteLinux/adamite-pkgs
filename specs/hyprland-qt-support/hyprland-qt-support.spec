Name:           hyprland-qt-support
Version:        0.1.0
Release:        2%{?dist}
Summary:        QML style for Hyprland's Qt apps
License:        BSD-3-Clause
URL:            https://github.com/hyprwm/hyprland-qt-support
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  pkgconfig(hyprlang) >= 0.6.0

%description
The org.hyprland.style QML style, used by Qt Quick apps from the Hyprland
project.

%prep
%autosetup -p1

%build
%cmake -DCMAKE_BUILD_TYPE=Release -DINSTALL_QMLDIR=%{_qt6_qmldir}
%cmake_build

%install
%cmake_install
# GNUInstallDirs is included before project(), so the libraries land in /usr/lib,
# which isn't searched on 64-bit systems.
%if "%{_libdir}" != "%{_prefix}/lib"
mkdir -p %{buildroot}%{_libdir}
mv %{buildroot}%{_prefix}/lib/libhyprland-quick-style*.so %{buildroot}%{_libdir}/
%endif

%files
%license LICENSE
%{_libdir}/libhyprland-quick-style.so
%{_libdir}/libhyprland-quick-style-impl.so
%{_qt6_qmldir}/org/hyprland/
