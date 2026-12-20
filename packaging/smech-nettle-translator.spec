%global nettle_min 4

Name:           smech-nettle-translator
Version:        0.1.0
Release:        1%{?dist}
Summary:        Compatibility headers that let nettle 3 API code build against nettle 4
License:        MIT
URL:            https://github.com/Smech-Labs/smech-nettle-translator
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3
BuildRequires:  nettle-devel >= %{nettle_min}
BuildRequires:  gcc

%description
Generates shim headers for the nettle 4 headers installed on the system, so C code written for the
nettle 3 API (the sha.h header and the length argument of the *_digest functions) builds unchanged.
This package holds the generator.

%package devel
Summary:        Compatibility headers for building nettle 3 API code against nettle 4
Requires:       nettle-devel >= %{nettle_min}

%description devel
Shim headers and a pkg-config file. Add BuildRequires: smech-nettle-translator-devel and build with
$(pkg-config --cflags smech-nettle-translator) to compile code written for the nettle 3 API.

%prep
%autosetup

%build

%install
install -d %{buildroot}%{python3_sitelib}
cp -a src/smech_nettle_translator %{buildroot}%{python3_sitelib}/
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/smech-nettle-translator <<'WRAP'
#!/usr/bin/python3
import sys
from smech_nettle_translator.cli import main
sys.exit(main())
WRAP
chmod 0755 %{buildroot}%{_bindir}/smech-nettle-translator
PYTHONPATH=src python3 -m smech_nettle_translator generate --destdir %{buildroot} --prefix %{_prefix} >/dev/null

%check
python3 -m unittest discover -s tests

%files
%license LICENSE
%doc README.md CHANGELOG.md
%{_bindir}/smech-nettle-translator
%{python3_sitelib}/smech_nettle_translator/

%files devel
%{_includedir}/smech-nettle-translator/
%{_datadir}/pkgconfig/smech-nettle-translator.pc

%changelog
* Sun Dec 20 2026 Smech <smech@smech.xyz> - 0.1.0-1
- Initial package
