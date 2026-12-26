Name:           steamos-manager
Version:        26.4.1
Release:        1%{?dist}
Summary:        SteamOS Manager: lets Steam set TDP, GPU clocks and performance profiles

# steamos-manager: MIT
# The Rust libraries built into it: the rest, listed in LICENSE.dependencies
License:        MIT AND LGPL-2.1-or-later AND BSD-3-Clause AND ISC AND Unicode-3.0 AND (Apache-2.0 OR MIT) AND (Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT) AND (BSD-3-Clause OR MIT OR Apache-2.0) AND (LGPL-2.1-only OR MIT OR Apache-2.0) AND (MIT OR Apache-2.0 OR LGPL-2.1-or-later) AND (Unlicense OR MIT) AND (Zlib OR Apache-2.0 OR MIT)
# Valve's GitHub mirror of SteamOS's steamos-manager.
URL:            https://github.com/evlaV/steamos-manager
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# The Rust libraries named in Cargo.lock, so the build needs no network: `cargo vendor --locked vendor`
# in the source, packed as vendor/. It is attached to the adamite-pkgs release of the same name.
Source1:        https://github.com/AdamiteLinux/adamite-pkgs/releases/download/%{name}-%{version}/%{name}-%{version}-vendor.tar.gz

BuildRequires:  cargo-rpm-macros
BuildRequires:  clang-devel
# The tests start their own D-Bus daemon.
BuildRequires:  dbus-daemon
# Its screen reader part reads GNOME's accessibility settings, and GLib aborts if the schema is missing.
BuildRequires:  gsettings-desktop-schemas
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(libudev)
BuildRequires:  speech-dispatcher-devel
BuildRequires:  systemd-rpm-macros

Requires:       gsettings-desktop-schemas

%description
The daemon behind Steam's quick access menu on SteamOS: TDP limit, GPU clocks,
performance profiles, battery charge limit and more, through D-Bus. A system part
runs as root and a user part runs in the session. Device support comes from the
profiles in /usr/share/steamos-manager/devices, which include the ROG Ally and
Legion Go. Built without its SDDM drop-in, CEC and screen-reader units.

%prep
%autosetup -p1 -a1
%cargo_prep -v vendor
# In /usr/libexec, SELinux's default label lets the root daemon run as a normal service.
sed -i 's|/usr/lib/steamos-manager|%{_libexecdir}/steamos-manager|' \
    data/system/steamos-manager.service data/user/steamos-manager.service

%build
%cargo_build
%cargo_license_summary
%{cargo_license} > LICENSE.dependencies
%cargo_vendor_manifest

%install
install -Dpm755 target/rpm/steamos-manager %{buildroot}%{_libexecdir}/steamos-manager
install -Dpm755 target/rpm/steamosctl %{buildroot}%{_bindir}/steamosctl
install -Dpm644 -t %{buildroot}%{_datadir}/steamos-manager/devices data/devices/*
install -Dpm644 -t %{buildroot}%{_datadir}/steamos-manager data/platform.toml
install -dm755 %{buildroot}%{_datadir}/steamos-manager/remotes.d
install -Dpm644 -t %{buildroot}%{_datadir}/dbus-1/interfaces data/interfaces/*
install -Dpm644 data/system/com.steampowered.SteamOSManager1.service \
    %{buildroot}%{_datadir}/dbus-1/system-services/com.steampowered.SteamOSManager1.service
install -Dpm644 data/system/com.steampowered.SteamOSManager1.conf \
    %{buildroot}%{_datadir}/dbus-1/system.d/com.steampowered.SteamOSManager1.conf
install -Dpm644 data/system/steamos-manager.service %{buildroot}%{_unitdir}/steamos-manager.service
install -Dpm644 data/user/com.steampowered.SteamOSManager1.service \
    %{buildroot}%{_datadir}/dbus-1/services/com.steampowered.SteamOSManager1.service
install -Dpm644 -t %{buildroot}%{_userunitdir} \
    data/user/steamos-manager.service data/user/steamos-manager-session-cleanup.service

%check
# These two connect to the session bus, which the build has none of, instead of the tests' own.
%cargo_test -- -- --skip job::test::test_job_emitted --skip sls::ftrace::test::ftrace_relay

%post
%systemd_post steamos-manager.service
%systemd_user_post steamos-manager.service steamos-manager-session-cleanup.service

%preun
%systemd_preun steamos-manager.service
%systemd_user_preun steamos-manager.service steamos-manager-session-cleanup.service

%postun
%systemd_postun_with_restart steamos-manager.service

%files
%license LICENSE LICENSE.dependencies cargo-vendor.txt
%doc README.md
%{_libexecdir}/steamos-manager
%{_bindir}/steamosctl
%{_datadir}/steamos-manager/
%{_datadir}/dbus-1/interfaces/com.steampowered.SteamOSManager1.xml
%{_datadir}/dbus-1/system-services/com.steampowered.SteamOSManager1.service
%{_datadir}/dbus-1/system.d/com.steampowered.SteamOSManager1.conf
%{_datadir}/dbus-1/services/com.steampowered.SteamOSManager1.service
%{_unitdir}/steamos-manager.service
%{_userunitdir}/steamos-manager.service
%{_userunitdir}/steamos-manager-session-cleanup.service
