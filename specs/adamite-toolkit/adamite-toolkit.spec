Name:           adamite-toolkit
Version:        0.2.0
Release:        1%{?dist}
Summary:        Command-line toolkit for Adamite

# The toolkit: AGPL-3.0-only
# The Rust libraries built into it: the rest, also listed in LICENSE.dependencies
License:        AGPL-3.0-only AND MIT AND (MIT OR Apache-2.0) AND (Unlicense OR MIT)
URL:            https://github.com/AdamiteLinux/adamite-toolkit
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# The Rust libraries named in Cargo.lock, so the build needs no network and the source RPM is complete.
# README.md says how to make it.
Source1:        %{url}/releases/download/v%{version}/%{name}-%{version}-vendor.tar.gz

BuildRequires:  cargo-rpm-macros

%description
The adamite command: checks and sets up Adamite features. It installs the
Bazaar app store from Flathub, and sets up Hyprland plugins, which hyprpm builds
in a Fedora Space so the host needs no compiler.

%prep
%autosetup -p1 -a1
%cargo_prep -v vendor

%build
%cargo_build
%cargo_license_summary
%{cargo_license} > LICENSE.dependencies
%cargo_vendor_manifest

%install
install -Dpm755 target/rpm/adamite %{buildroot}%{_bindir}/adamite

%check
%cargo_test

%files
%license LICENSE LICENSE.dependencies cargo-vendor.txt
%doc HANDOFF.md
%{_bindir}/adamite
