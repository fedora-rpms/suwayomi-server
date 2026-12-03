#
# spec file for package suwayomi-server
#
# All modifications and additions to the file contributed by third parties
# remain the property of their copyright owners, unless otherwise agreed
# upon. The license for this file, and modifications and additions to the
# file, is the same license as for the pristine package itself (unless the
# license for the pristine package is not an Open Source License, in which
# case the license is the MIT License). An "Open Source License" is a
# license that conforms to the Open Source Definition (Version 1.9)
# published by the Open Source Initiative.
#

%define upstream_commit 9f8cc818b5df6d0e7e10e0de415903635d2c04de
%define gradle_version 9.7.1
%define webui_revision r3518
%define webui_md5 4300ee013d23873539e4437f6dae3a19
%define javahome %{_prefix}/lib/jvm/java-25-openjdk
%define gradle_env \
export JAVA_HOME="%{javahome}" \
export GRADLE_USER_HOME="$PWD/.gradle-home" \
export SUWAYOMI_MAVEN_REPO="$PWD/maven" \
export SUWAYOMI_VERSION="%{version}" \
export SUWAYOMI_WEBUI_MD5="%{webui_md5}" \
export ProductBuildType=Stable \
export ProductName=Suwayomi-Server \
export SOURCE_DATE_EPOCH \
: "${SOURCE_DATE_EPOCH:=1795290615}" \
%{nil}
%define gradle_cmd ./gradle-%{gradle_version}/bin/gradle --offline --no-daemon --console=plain --max-workers=2
%define gradle_java -Dorg.gradle.jvmargs=-Xmx3g -Dorg.gradle.java.installations.auto-download=false -Pkotlin.compiler.execution.strategy=in-process
Name:           suwayomi-server
Version:        2.4.2373
Release:        1%{?dist}
Summary:        Manga reader server compatible with Tachiyomi extensions
License:        Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND CC0-1.0 AND EPL-2.0 AND LGPL-2.1-only AND MIT AND MPL-2.0 AND SAX-PD-2.0 AND Unicode-3.0 AND UPL-1.0 AND W3C
URL:            https://github.com/Suwayomi/Suwayomi-Server
Source0:        https://codeload.github.com/Suwayomi/Suwayomi-Server/tar.gz/%{upstream_commit}#/%{name}-%{version}.tar.gz
Source1:        https://downloads.gradle.org/distributions/gradle-%{gradle_version}-bin.zip
Source2:        https://github.com/Suwayomi/Suwayomi-WebUI-preview/releases/download/%{webui_revision}/Suwayomi-WebUI-%{webui_revision}.zip
Source3:        maven-lock.tsv
Source4:        %{name}.service
Source5:        %{name}.sysusers
Source6:        %{name}.sh
Source7:        %{name}-sources.sha256
Source8:        LICENSE.cron4j
Source9:        %{name}-sources.md
Source10:       %{name}.desktop
Source11:       %{name}-maven.py
Source12:       LICENSE.maven-lock
Source13:       %{name}-maven.tar.zst
Source14:       https://repo1.maven.org/maven2/it/sauronsoftware/cron4j/cron4j/2.2.5/cron4j-2.2.5-sources.jar

Patch0:         0001-Pin-offline-build-inputs-and-server-defaults.patch
Patch1:         0002-Use-libarchive-for-RAR-on-Fedora.patch
BuildRequires:  desktop-file-utils
BuildRequires:  gcc
BuildRequires:  java-25-openjdk-devel
BuildRequires:  python3
BuildRequires:  redhat-rpm-config
BuildRequires:  systemd-rpm-macros
BuildRequires:  tar
BuildRequires:  unzip
BuildRequires:  zstd
Requires:       java-25-openjdk-headless
Requires:       libarchive%{?_isa}
Recommends:     xdg-utils
Provides:       suwayomi = %{version}-%{release}
ExclusiveArch:  x86_64
%{?systemd_requires}

%description
Suwayomi Server serves a browser-based manga library and reader. It can use
extensions built for Tachiyomi or Mihon and manage downloads and reading
progress. This package includes the WebUI and a service unit.

%prep
(cd "%{_sourcedir}" && sha256sum --strict -c "%{SOURCE7}")

%autosetup -n Suwayomi-Server-%{upstream_commit} -p1
rm -f gradle/wrapper/gradle-wrapper.jar
unzip -q "%{SOURCE1}"
tar --zstd -xf "%{SOURCE13}"
python3 "%{SOURCE11}" verify "%{SOURCE3}" maven
install -m 0644 "%{SOURCE2}" server/src/main/resources/WebUI.zip
test "$(unzip -p "%{SOURCE2}" revision)" = "%{webui_revision}"

%build
%{gradle_env}
%{gradle_cmd} %{gradle_java} :server:shadowJar

gcc %{optflags} -fPIC -shared -pthread %{?build_ldflags} \
    scripts/resources/catch_abort.c -o catch_abort.so

%install
install -Dm 0644 "server/build/Suwayomi-Server-v%{version}.jar" \
    "%{buildroot}%{_libexecdir}/%{name}/Suwayomi-Server.jar"
install -Dm 0644 maven/it/sauronsoftware/cron4j/cron4j/2.2.5/cron4j-2.2.5.jar \
    "%{buildroot}%{_libexecdir}/%{name}/cron4j.jar"
install -Dm 0755 catch_abort.so "%{buildroot}%{_libexecdir}/%{name}/catch_abort.so"
install -Dm 0644 "%{SOURCE4}" "%{buildroot}%{_unitdir}/%{name}.service"
install -Dm 0644 "%{SOURCE5}" "%{buildroot}%{_sysusersdir}/%{name}.conf"
install -Dm 0644 "%{SOURCE10}" "%{buildroot}%{_datadir}/applications/%{name}.desktop"
install -Dm 0644 server/src/main/resources/icon/faviconlogo-128.png \
    "%{buildroot}%{_datadir}/pixmaps/%{name}.png"
install -d "%{buildroot}%{_bindir}"
sed -e 's|@LIBEXECDIR@|%{_libexecdir}/%{name}|g' \
    -e 's|@JAVA@|%{javahome}/bin/java|g' \
    "%{SOURCE6}" > "%{buildroot}%{_bindir}/%{name}"
chmod 0755 "%{buildroot}%{_bindir}/%{name}"
ln -s %{name} "%{buildroot}%{_bindir}/suwayomi"

cp server/src/main/kotlin/eu/kanade/tachiyomi/LICENSE LICENSE.Tachiyomi
cp "%{SOURCE8}" "%{SOURCE9}" .

%check
%{gradle_env}
%{gradle_cmd} %{gradle_java} :server:test

jar="%{buildroot}%{_libexecdir}/%{name}/Suwayomi-Server.jar"
unzip -p "$jar" META-INF/MANIFEST.MF | tr -d '\r' > manifest
grep -Fx "Main-Class: suwayomi.tachidesk.MainKt" manifest
grep -Fx "Specification-Version: v%{version}" manifest
if grep -qi '^Class-Path:' manifest; then
    echo "Unexpected Class-Path in the server JAR manifest" >&2
    exit 1
fi
unzip -p "$jar" WebUI.zip > built-webui.zip
cmp "%{SOURCE2}" built-webui.zip
sh -n "%{buildroot}%{_bindir}/%{name}"
desktop-file-validate "%{buildroot}%{_datadir}/applications/%{name}.desktop"
unzip -Z1 "$jar" > jar-contents
if grep -q '^com/github/junrar/' jar-contents; then
    echo "Unexpected Junrar classes in the server JAR" >&2
    exit 1
fi

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files
%license LICENSE LICENSE.Tachiyomi LICENSE.cron4j
%doc %{name}-sources.md
%{_bindir}/suwayomi
%{_bindir}/%{name}
%{_datadir}/applications/%{name}.desktop
%{_datadir}/pixmaps/%{name}.png
%dir %{_libexecdir}/%{name}
%{_libexecdir}/%{name}/Suwayomi-Server.jar
%{_libexecdir}/%{name}/catch_abort.so
%{_libexecdir}/%{name}/cron4j.jar
%{_sysusersdir}/%{name}.conf
%{_unitdir}/%{name}.service

%changelog
* Thu Dec 03 2026 Codex <codex@openai.com> - 2.4.2373-1
- Port the openSUSE package to Fedora 44, 45 and Rawhide.
- Prepare SHA-256-locked Maven inputs with COPR make_srpm and build offline.
- Use Fedora's OpenJDK 25, systemd RPM macros and libarchive for CBR files.
