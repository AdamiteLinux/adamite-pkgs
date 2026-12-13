%global glaze_version 6.1.0

Name:           hyprshutdown
Version:        0.1.2
Release:        2%{?dist}
Summary:        Graceful shutdown utility for Hyprland

# hyprshutdown: BSD-3-Clause
# glaze (header-only, compiled in): MIT
License:        BSD-3-Clause AND MIT
URL:            https://github.com/hyprwm/hyprshutdown
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# hyprshutdown's CMake fetches glaze from git at build time; ship the release
# it pins instead.
Source1:        https://github.com/stephenberry/glaze/archive/v%{glaze_version}/glaze-%{glaze_version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(hyprtoolkit)
BuildRequires:  pkgconfig(hyprutils) >= 0.11.0
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(pixman-1)

Provides:       bundled(glaze) = %{glaze_version}

%description
Asks open apps to close and waits for them before Hyprland exits, shuts down
or reboots, so they can save their state.

%prep
%autosetup -p1 -a1
cp -p glaze-%{glaze_version}/LICENSE LICENSE-glaze

%build
%cmake \
    -DCMAKE_BUILD_TYPE=Release \
    -DFETCHCONTENT_FULLY_DISCONNECTED=ON \
    -DFETCHCONTENT_SOURCE_DIR_GLAZE=$PWD/glaze-%{glaze_version}
%cmake_build

%install
%cmake_install
# glaze's own install rules.
rm -rf %{buildroot}%{_includedir} %{buildroot}%{_datadir}/glaze %{buildroot}%{_libdir}/cmake

%files
%license LICENSE LICENSE-glaze
%{_bindir}/%{name}
