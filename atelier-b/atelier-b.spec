%global abver    26.12
%global abdir    /opt/atelierb-free-%{abver}
%global vendor_rpm atelierb-free-%{abver}-fedora-44.rpm

# Repackaged prebuilt vendor binaries: keep them intact. rpm generates the
# Requires from them (Qt 6, ICU, ...), except for the private libFastCgiQt.so;
# nothing under /opt is a Provides for other packages.
%global debug_package %{nil}
%global __brp_strip %{nil}
%global __brp_strip_static_archive %{nil}
%global __brp_strip_comment_note %{nil}
%global __brp_check_rpaths %{nil}
%global __provides_exclude_from ^/opt/.*$
%global __requires_exclude ^libFastCgiQt\\.so.*$

Name:           atelier-b
Version:        %{abver}
Release:        1%{?dist}
Summary:        Atelier B Community Edition - IDE for the B method

# Atelier B Community Edition is proprietary freeware (no open-source license);
# the EULA is shipped under share/doc/licensing/ inside the install tree.
License:        LicenseRef-Atelier-B-Community
URL:            https://www.atelierb.eu/
# Source0 is ClearSy's official Fedora 44 binary RPM, repackaged here. It needs
# Qt >= 6.11 and ICU 77: libicu on Fedora 44, the libicu77 compat package on 45.
Source0:        https://www.atelierb.eu/wp-content/uploads/2026/12/%{vendor_rpm}
Source1:        atelier-b.desktop

ExclusiveArch:  x86_64
BuildRequires:  cpio
BuildRequires:  desktop-file-utils

Requires:       hicolor-icon-theme

%description
Atelier B is an IDE for the B method: it supports writing B and Event-B models,
type-checking them, generating proof obligations and discharging them with
automatic and interactive provers. This package repackages ClearSy's official
Community Edition Linux build, which uses the system Qt 6 and ICU.

%prep
%autosetup -c -T

%build
# Nothing to build; this repackages ClearSy's prebuilt binary distribution.

%install
# Unpack ClearSy's vendor RPM payload into the buildroot (/opt + /usr/lib).
( cd %{buildroot} && rpm2cpio %{SOURCE0} | cpio -idmu --quiet )
# Drop the vendor's build-id symlinks (they would clash with rpm's own handling).
rm -rf %{buildroot}%{_prefix}/lib/.build-id

# The binaries' RUNPATH is $ORIGIN/../lib, but the vendor ships libFastCgiQt.so
# (needed by bbatchdispatcher) in lib64.
ln -s lib64 %{buildroot}%{abdir}/lib

install -dm 0755 %{buildroot}%{_bindir}
ln -s ../..%{abdir}/bin/AtelierB %{buildroot}%{_bindir}/%{name}

# Desktop entry and icon.
desktop-file-install --dir=%{buildroot}%{_datadir}/applications %{SOURCE1}
install -Dpm 0644 %{buildroot}%{abdir}/share/icons/AtelierB128.png \
    %{buildroot}%{_datadir}/icons/hicolor/128x128/apps/%{name}.png

# Expose the EULA as the package license too.
cp -p %{buildroot}%{abdir}/share/doc/licensing/LicenseAtelierB_en.pdf .

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{name}.desktop

%files
%license LicenseAtelierB_en.pdf
%{abdir}
%{_bindir}/%{name}
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/128x128/apps/%{name}.png

%changelog
* Mon Dec 21 2026 Denis Efremov <efremov@linux.com> - 26.12-1
- Update to 26.12, repackaging the vendor's Fedora 44 build (now Qt 6)
- Drop the bundled ICU 73; use the system ICU and automatic Requires
- Make bbatchdispatcher find its private libFastCgiQt.so

* Sun Jun 07 2026 Denis Efremov <efremov@linux.com> - 24.04.2-1
- Initial package: repackage ClearSy's Community Edition Linux build,
  bundling ICU 73 for current Fedora
