Name:           hyprqt6engine
Version:        0.1.0
Release:        2%{?dist}
Summary:        Qt 6 platform theme and style for Hyprland
License:        BSD-3-Clause
URL:            https://github.com/hyprwm/hyprqt6engine
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  cmake(KF6ColorScheme)
BuildRequires:  cmake(KF6Config)
BuildRequires:  cmake(KF6IconThemes)
BuildRequires:  pkgconfig(hyprlang)
BuildRequires:  pkgconfig(hyprutils)

# The platform theme uses Qt's private API, so it only works with the exact Qt
# it was built against. When Fedora updates Qt, bump Release to rebuild it.
%{?_qt6:Requires: %{_qt6}%{?_isa} = %{_qt6_version}}

%description
A Qt 6 platform theme and widget style configured with hyprlang, as a
replacement for qt6ct. Built with KDE Frameworks, so KDE color schemes and
icon themes work. Apps use it with QT_QPA_PLATFORMTHEME=hyprqt6engine.

%prep
%autosetup -p1
# Since Qt 6.10, private modules are only found when asked for by name.
sed -i 's/COMPONENTS BuildInternals Core Widgets)/COMPONENTS BuildInternals Core Widgets GuiPrivate WidgetsPrivate)/' CMakeLists.txt
grep -q 'Widgets GuiPrivate WidgetsPrivate)' CMakeLists.txt

%build
%cmake -DCMAKE_BUILD_TYPE=Release -DPLUGINDIR=%{_qt6_plugindir}
%cmake_build

%install
%cmake_install

%files
%license LICENSE
%{_libdir}/libhyprqt6engine-common.so
%{_qt6_plugindir}/platformthemes/libhyprqt6engine.so
%{_qt6_plugindir}/styles/libhypr-style.so
