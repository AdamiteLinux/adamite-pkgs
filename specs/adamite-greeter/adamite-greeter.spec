Name:           adamite-greeter
Version:        0.3.0
Release:        1%{?dist}
Summary:        Touch-friendly login window for greetd, and lock screen

# The greeter: AGPL-3.0-only
# src/adwaita.css, from libadwaita: LGPL-2.1-or-later
# data/desktops, the logos: LGPL-3.0-or-later, BSD-3-Clause, CC-BY-SA-4.0 and MIT
# The Rust libraries built into it: the rest, also listed in LICENSE.dependencies
License:        AGPL-3.0-only AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND BSD-3-Clause AND CC-BY-SA-4.0 AND Apache-2.0 AND MIT AND (Apache-2.0 OR MIT) AND (Unlicense OR MIT)
URL:            https://github.com/AdamiteLinux/adamite-greeter
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# The Rust libraries named in Cargo.lock, so the build needs no network and the source RPM is complete.
# README.md says how to make it.
Source1:        %{url}/releases/download/v%{version}/%{name}-%{version}-vendor.tar.gz

BuildRequires:  cargo-rpm-macros
BuildRequires:  gawk
BuildRequires:  pkgconfig(gtk4) >= 4.16
BuildRequires:  pkgconfig(gtk4-layer-shell-0)
BuildRequires:  pkgconfig(libadwaita-1) >= 1.6
BuildRequires:  pkgconfig(pam)
BuildRequires:  systemd-rpm-macros

Requires:       cage
Requires:       gawk
Requires:       greetd
Requires:       greetd-selinux
Requires:       pam
Requires:       swayidle
Requires:       wlr-randr
# For the Fingerprint button, which only shows if there is a reader.
Recommends:     fprintd-pam

%description
A graphical login window for greetd with its own touch keyboard. It runs inside
the Cage compositor. To use it, set the command in /etc/greetd/config.toml to
adamite-greeter-session.

adamite-lock is the same window as a lock screen, for desktops with
ext-session-lock such as Hyprland, niri and labwc. Lock with
"systemctl --user start adamite-lock". adamite-lock-watch.service, off by
default, also locks before sleep.

%prep
%autosetup -p1 -a1
%cargo_prep -v vendor
# The vendor folder also has the touch keyboard, which isn't from crates.io. The tag is the one in Cargo.toml.
cat >> .cargo/config.toml <<'CONFIG'

[source.adamite-keyboard]
git = "https://github.com/AdamiteLinux/adamite-keyboard"
tag = "v0.1.1"
replace-with = "vendored-sources"
CONFIG

%build
%cargo_build
%cargo_license_summary
%{cargo_license} > LICENSE.dependencies
%cargo_vendor_manifest

%install
install -Dpm755 -t %{buildroot}%{_bindir} target/rpm/%{name} target/rpm/adamite-lock data/%{name}-session data/%{name}-screen
install -Dpm644 -t %{buildroot}%{_tmpfilesdir} data/%{name}.conf
install -Dpm644 -t %{buildroot}%{_userunitdir} data/adamite-lock.service data/adamite-lock-watch.service
for f in %{name} adamite-lock adamite-lock-fingerprint; do
    install -Dpm644 data/$f.pam %{buildroot}%{_sysconfdir}/pam.d/$f
done

%check
%cargo_test

%post
%systemd_user_post adamite-lock-watch.service

%preun
%systemd_user_preun adamite-lock.service adamite-lock-watch.service

%files
%license LICENSE LICENSE.dependencies cargo-vendor.txt data/desktops/SOURCES.md
%{_bindir}/%{name}
%{_bindir}/%{name}-session
%{_bindir}/%{name}-screen
%{_bindir}/adamite-lock
%{_tmpfilesdir}/%{name}.conf
%{_userunitdir}/adamite-lock.service
%{_userunitdir}/adamite-lock-watch.service
%config(noreplace) %{_sysconfdir}/pam.d/%{name}
%config(noreplace) %{_sysconfdir}/pam.d/adamite-lock
%config(noreplace) %{_sysconfdir}/pam.d/adamite-lock-fingerprint
