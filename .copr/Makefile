outdir ?= $(CURDIR)
spec ?= suwayomi-server.spec

.PHONY: srpm
srpm:
	@set -eu; \
	spec_file="$(or $(spec),suwayomi-server.spec)"; \
	if [ -d "$$spec_file" ]; then \
	    spec_file="$$spec_file/suwayomi-server.spec"; \
	fi; \
	spec_file=$$(realpath -e -- "$$spec_file"); \
	packaging_dir=$$(dirname -- "$$spec_file"); \
	mkdir -p -- "$(outdir)"; \
	output_dir=$$(realpath -e -- "$(outdir)"); \
	if ! command -v spectool >/dev/null || ! command -v rpmbuild >/dev/null || \
	   ! command -v python3 >/dev/null || ! command -v curl >/dev/null || \
	   ! command -v tar >/dev/null || ! command -v zstd >/dev/null; then \
	    dnf -y install rpmdevtools rpm-build python3 /usr/bin/curl tar zstd; \
	fi; \
	workspace=$$(mktemp -d); \
	trap 'rm -rf -- "$$workspace"' EXIT; \
	sources="$$workspace/SOURCES"; \
	mkdir -- "$$sources"; \
	spectool -l "$$spec_file" > "$$workspace/source-list"; \
	while read -r tag location; do \
	    case "$$location" in \
	        https://*|suwayomi-server-maven.tar.zst) continue ;; \
	    esac; \
	    cp -- "$$packaging_dir/$$location" "$$sources/"; \
	done < "$$workspace/source-list"; \
	spectool -g -C "$$sources" "$$spec_file"; \
	(cd "$$sources" && sha256sum --strict -c suwayomi-server-sources.sha256); \
	python3 "$$sources/suwayomi-server-maven.py" fetch \
	    "$$sources/maven-lock.tsv" "$$workspace/maven"; \
	tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner \
	    --mode='u+rwX,go+rX,go-w' -I 'zstd -T2' \
	    -cf "$$sources/suwayomi-server-maven.tar.zst" -C "$$workspace" maven; \
	rpmbuild -bs \
	    --define "_topdir $$workspace" \
	    --define "_sourcedir $$sources" \
	    --define "_srcrpmdir $$output_dir" \
	    "$$spec_file"
