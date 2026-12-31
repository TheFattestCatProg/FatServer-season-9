BUILD_DIR := build
MM := python mm.py
CLIENT_DIR := client

.PHONY: archives
archives: force
	mkdir -p ${BUILD_DIR}
	${MM} profile client-minimal ${CLIENT_DIR}/mods
	cd client ; zip -r ../${BUILD_DIR}/client-minimal.zip . ; cd ..

	${MM} profile client-full ${CLIENT_DIR}/mods
	cd client ; zip -r ../${BUILD_DIR}/client-full.zip . ; cd ..

force:;
