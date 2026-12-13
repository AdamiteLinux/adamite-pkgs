%global glaze_version 6.1.0

Name:           hyprsysteminfo
Version:        0.2.0
Release:        2%{?dist}
Summary:        Shows information about the running system

# hyprsysteminfo: BSD-3-Clause
# glaze (header-only, compiled in): MIT
License:        BSD-3-Clause AND MIT
URL:            https://github.com/hyprwm/hyprsysteminfo
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# hyprsysteminfo's CMake fetches glaze from git at build time; ship the release
# it pins instead.
Source1:        https://github.com/stephenberry/glaze/archive/v%{glaze_version}/glaze-%{glaze_version}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(hyprtoolkit)
BuildRequires:  pkgconfig(hyprutils) >= 0.10.2
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libpci)
BuildRequires:  pkgconfig(pixman-1)

Provides:       bundled(glaze) = %{glaze_version}

# Its copy button runs wl-copy.
Requires:       wl-clipboard

%description
A small hyprtoolkit app that shows the system, hardware and Hyprland version,
with a button to copy it all for bug reports.

%prep
%autosetup -p1 -a1
cp -p glaze-%{glaze_version}/LICENSE LICENSE-glaze
# CMake fetches glaze but never links it, so its headers aren't found.
sed -i 's/^target_link_libraries(hyprsysteminfo PkgConfig::deps)$/target_link_libraries(hyprsysteminfo PkgConfig::deps glaze::glaze)/' CMakeLists.txt
grep -q 'PkgConfig::deps glaze::glaze' CMakeLists.txt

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
%{_datadir}/applications/%{name}.desktop
