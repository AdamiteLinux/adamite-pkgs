Name:           hhd
Version:        4.1.12
Release:        1%{?dist}
Summary:        Handheld Daemon: controllers, buttons, TDP and fans of gaming handhelds

License:        LGPL-2.1-or-later
URL:            https://github.com/hhd-dev/hhd
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3-babel
BuildRequires:  python3-build
BuildRequires:  python3-installer
BuildRequires:  python3-setuptools
BuildRequires:  python3-wheel
BuildRequires:  systemd-rpm-macros

Requires:       hidapi
Requires:       libusb1
Requires:       python3-evdev
Requires:       python3-gobject-base
Requires:       python3-pyroute2
Requires:       python3-pyserial
Requires:       python3-pyyaml
Requires:       python3-rich
Requires:       python3-setuptools
Requires:       python3-xlib
Obsoletes:      adjustor < 3

%description
Handheld Daemon makes the built-in controls of gaming handhelds such as the ROG
Ally, Legion Go and Steam Deck work as one controller Steam understands,
including their extra buttons, and can manage TDP, fans, RGB and charge limits.
Its settings UI, hhd-ui, is a separate package. Upstream's spec, with the hwdb
file under /usr instead of /etc.

%prep
%autosetup -n %{name}-%{version}

%build
%{python3} -m babel.messages.frontend compile -D hhd -d ./i18n
%{python3} -m babel.messages.frontend compile -D adjustor -d ./i18n || :
cp -rf ./i18n/* ./src/hhd/i18n
%{python3} -m build --wheel --no-isolation

%install
%{python3} -m installer --destdir=%{buildroot} dist/*.whl
install -Dpm644 usr/lib/udev/rules.d/83-%{name}.rules %{buildroot}%{_udevrulesdir}/83-%{name}.rules
install -Dpm644 usr/lib/udev/hwdb.d/83-%{name}.hwdb %{buildroot}%{_udevhwdbdir}/83-%{name}.hwdb
install -Dpm644 -t %{buildroot}%{_unitdir} usr/lib/systemd/system/%{name}.service \
    usr/lib/systemd/system/%{name}@.service

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files
%doc readme.md
%license LICENSE
%{_bindir}/%{name}*
%{python3_sitelib}/%{name}*
%{python3_sitelib}/adjustor*
%{_udevrulesdir}/83-%{name}.rules
%{_udevhwdbdir}/83-%{name}.hwdb
%{_unitdir}/%{name}.service
%{_unitdir}/%{name}@.service
