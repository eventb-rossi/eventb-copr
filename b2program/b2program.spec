%global commit      6deb3e17a4cdb97ccc2e2946f7aaafb8e5fa2ba6
%global shortcommit 6deb3e1
%global snapdate    20260512
%global parser_commit      2855185e34bceb793ca87a57cfd121c297cbf31e
%global parser_shortcommit 2855185

Name:           b2program
Version:        0.1.0
Release:        0.2.%{snapdate}git%{shortcommit}%{?dist}
Summary:        Multi-target code generator from high-level B to Java, C++, Python, Rust, TS

# B2Program declares no license: it is a read-only mirror of the STUPS GitLab
# repository, which ships none. Upstream makes no license grant, so this is
# recorded as such rather than guessed. Packaged for Copr only; adjust if
# upstream clarifies licensing.
License:        LicenseRef-None
URL:            https://github.com/favu100/b2program
# B2Program publishes no tagged releases (a perpetual 0.1.0-SNAPSHOT), so this
# is pinned to a known-good master commit (dated 2026-05-12).
Source0:        https://github.com/favu100/b2program/archive/%{commit}.tar.gz#/%{name}-%{shortcommit}.tar.gz
# b2program depends on antlr-parser 0.1.0-SNAPSHOT, which has no release and is
# deleted from Sonatype's snapshot repository after 90 days, so build it from
# source. This is the commit that snapshot was built from.
Source1:        https://github.com/hhu-stups/antlr-parser/archive/%{parser_commit}.tar.gz#/antlr-parser-%{parser_shortcommit}.tar.gz

BuildArch:      noarch
# Built from source with Gradle (downloads the Gradle distribution + Maven
# dependencies, so the Copr project needs network access). The Gradle 9.4
# wrapper does not run on JDK 25/26 and B2Program targets Java 17 bytecode, so
# the build uses Temurin 21 from Adoptium.
BuildRequires:  temurin-21-jdk
BuildRequires:  javapackages-filesystem
Requires:       java-headless >= 1:17
Requires:       javapackages-filesystem

%description
B2Program generates source code in Java, C++, Python, Rust or TypeScript from
high-level formal B machines. It is the code-generation backend developed at the
University of Düsseldorf (STUPS group).

%prep
%autosetup -n %{name}-%{commit} -a 1
mv antlr-parser-%{parser_commit} antlr-parser
# The parser embeds its commit id, but the tarball is not a git checkout.
sed -i 's/= readCurrentGitCommit()$/= "%{parser_commit}"/' antlr-parser/build.gradle
grep -q '= "%{parser_commit}"$' antlr-parser/build.gradle

%build
export JAVA_HOME=/usr/lib/jvm/java-21-temurin-jdk
export GRADLE_USER_HOME="$(pwd)/.gradle"
# fatJar unpacks the parser jar without declaring a dependency on the task that
# builds it, so build that jar first.
./gradlew --no-daemon --include-build antlr-parser :antlr-parser:jar
./gradlew --no-daemon --include-build antlr-parser fatJar -x test

%install
install -dm 0755 %{buildroot}%{_javadir}/%{name}
install -pm 0644 build/libs/B2Program-all-*.jar \
    %{buildroot}%{_javadir}/%{name}/%{name}.jar

install -dm 0755 %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{name} <<'EOF'
#!/bin/sh
exec /usr/bin/java -jar %{_javadir}/b2program/b2program.jar "$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/%{name}

%files
%doc README.md
%dir %{_javadir}/%{name}
%{_javadir}/%{name}/%{name}.jar
%{_bindir}/%{name}

%changelog
* Mon Dec 21 2026 Denis Efremov <efremov@linux.com> - 0.1.0-0.2.20260512git6deb3e1
- Build antlr-parser from source: its snapshot has expired from Sonatype

* Sun Jun 07 2026 Denis Efremov <efremov@linux.com> - 0.1.0-0.1.20260512git6deb3e1
- Initial package, pinned to master commit 6deb3e1
