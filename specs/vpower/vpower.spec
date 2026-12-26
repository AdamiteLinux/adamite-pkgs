Name:           vpower
Version:        1.6.5
Release:        1%{?dist}
Summary:        Battery metrics for Steam's interface

# vpower: MIT
# The Rust libraries built into it: the rest, listed in LICENSE.dependencies
License:        MIT AND (Apache-2.0 OR MIT)
# Valve's GitHub mirror of SteamOS's vpower.
URL:            https://github.com/evlaV/vpower
Source0:        %{url}/archive/%{version}/%{name}-%{version}.tar.gz
# The Rust libraries named in Cargo.lock, so the build needs no network: `cargo vendor --locked vendor`
# in the source, packed as vendor/. It is attached to the adamite-pkgs release of the same name.
Source1:        https://github.com/AdamiteLinux/adamite-pkgs/releases/download/%{name}-%{version}/%{name}-%{version}-vendor.tar.gz

BuildRequires:  cargo-rpm-macros
BuildRequires:  lm_sensors-devel
BuildRequires:  systemd-rpm-macros

%description
Reads the battery and writes the figures Steam's interface shows, such as time
left and charge rate, to /run/vpower, as on SteamOS. Adamite's Gaming Mode
starts it as /usr/libexec/vpower for the length of the session.

%prep
%autosetup -p1 -a1
%cargo_prep -v vendor

%build
%cargo_build
%cargo_license_summary
%{cargo_license} > LICENSE.dependencies
%cargo_vendor_manifest

%install
install -Dpm755 target/rpm/vpower %{buildroot}%{_libexecdir}/vpower
install -dm755 %{buildroot}%{_tmpfilesdir}
echo 'd /run/vpower 1777 root root -' > %{buildroot}%{_tmpfilesdir}/vpower.conf

%files
%license LICENSE LICENSE.dependencies cargo-vendor.txt
%{_libexecdir}/vpower
%{_tmpfilesdir}/vpower.conf
