%define version_name_suffix() %{lua: x=string.gsub(rpm.expand("%*"),"([0-9]+)%.([0-9]+).*","%1%2"); print(x)}

Summary:        Crosscompiling environment
License:        GPL-2.0-or-later AND LGPL-2.1-or-later AND MIT
URL:            https://github.com/sailfishos/scratchbox2
Name:           scratchbox2
Version:        2.3.90+git58
Release:        0
Source:         %{name}-%{version}.tar.gz
%if 0%{?!suse_version:1}
ExclusiveArch:  %{ix86} %{x86_64} x86_64
%endif
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  make
BuildRequires:  pkgconfig(lua)
%if 0%{?suse_version}
BuildRequires:  lua-luaposix
Requires:       lua%{version_name_suffix %lua_version}-luaposix
%else
BuildRequires:  lua-posix
Requires:       lua-posix
%endif
Requires:       libsb2 = %{version}-%{release}

%description
Scratchbox2 crosscompiling environment

%package -n libsb2
Summary:        Scratchbox2 preload library
License:        LGPL-2.1-or-later

%description -n libsb2
Scratchbox2 preload library.

%package docs
Summary:        Scratchbox2 docs
BuildArch:      noarch

%description docs
Scratchbox2 man pages.

%ifarch %{ix86}
# Workaround crashes in libsb2 for programs compiled with non-default
# the stack boundary i.e , such as 3.  only happens on x86_32.
# Examples are: busybox and potentially valgrind.
# (the latter doesn't work fully in sb2.)
# Can be removed with GCC 15. See: JB#63809
%global optflags %(echo %{optflags} | sed 's|-msse2||')
%endif

%prep
%autosetup
# Tell autoconf the package version
# Note we don't strip the version here to not remove the indicator
# for a development build
echo %{version} > .tarball-version

%build
./autogen.sh
# FIXME: switch to vpath macros once we have them
%define build_dir %{_builddir}/build-%{_arch}
%define source_dir %{_builddir}%{?buildsubdir:/%{buildsubdir}}
mkdir -p %{build_dir}
%global _configure %{source_dir}/configure
(
    cd %{build_dir}
    %configure
)
%make_build -C %{build_dir} -f %{source_dir}/Makefile

%install
%make_install -C %{build_dir} -f %{source_dir}/Makefile

install -D -m 644 utils/sb2.bash %{buildroot}/%{_datadir}/bash-completion/completions/sb2

%check
# Rpmlint suggest to add it even thou we don't
# have any checks so far

%files
%license LICENSE.GPL2 LICENSE.MIT LICENSE.LGPL2.1
%{_bindir}/sb2*
%dir %{_datadir}/scratchbox2
%{_datadir}/scratchbox2/*
%dir %{_datadir}/bash-completion/completions
%{_datadir}/bash-completion/completions/sb2

%files docs
%doc %{_mandir}/man1/*
%doc %{_mandir}/man7/*

%files -n libsb2
%license LICENSE.LGPL2.1
%dir %{_libdir}/libsb2
%{_libdir}/libsb2/*
