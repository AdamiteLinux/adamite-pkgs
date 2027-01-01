# Upstream's prebuilt release, which is built with Blood 0.0.28. Blood isn't in Fedora, so it isn't rebuilt here.
%global debug_package %{nil}

Name:           oplusplus
Version:        0.7.1
Release:        1%{?dist}
Summary:        Lua 5.5 interpreter with a JIT compiler, written in Blood

# O++: MIT. fpfmt (float formatting) has its own license, and the Blood parts it ships are MIT too.
License:        MIT AND LicenseRef-fpfmt
URL:            https://oplusplus.org
# The release's Linux x86-64 archive, with its SHA-256 from the release's digest.
Source0:        https://github.com/oplusplus/oplusplus/releases/download/v%{version}/opp-%{version}-linux-x86_64.tar.xz

ExclusiveArch:  x86_64

%description
O++ is a Lua 5.5 interpreter with a JIT compiler for x86-64 and ARM64, with
Lua 5.1 and LuaJIT compatibility modes. Adamite uses it to run the optional
Lua configuration of its programs.

%package devel
Summary:        Headers and library for embedding O++
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
The O++ C API: the Lua headers and libopp.so, for programs written in C, C++ or
Python that embed the interpreter.

%prep
%setup -q -n opp-%{version}-linux-x86_64

%install
install -Dpm755 opp %{buildroot}%{_bindir}/opp
install -Dpm755 libopp.so %{buildroot}%{_libdir}/libopp.so
install -dm755 %{buildroot}%{_includedir}/opp
install -pm644 include/*.h opp.h %{buildroot}%{_includedir}/opp/

%check
echo 'assert(1 + 1 == 2)' > check.lua
./opp check.lua

%files
%license LICENSE LICENSE-fpfmt licenses/blood-LICENSE licenses/blood-THIRD-PARTY-NOTICES.md licenses/blood-UNICODE-LICENSE.txt
%{_bindir}/opp

%files devel
%{_libdir}/libopp.so
%{_includedir}/opp/
