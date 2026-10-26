PORTNAME=	qubes-core-agent
DISTVERSION=	4.2.8
CATEGORIES=	sysutils

USE_GITHUB=	yes
GH_ACCOUNT=	QubesOS
GH_PROJECT=	qubes-core-agent-linux
GH_TAGNAME=	v${DISTVERSION}

MAINTAINER=	_deadbeef@tuta.com
COMMENT=	The Qubes core files for installation inside a Qubes VM.
WWW=		https://qubes-os.org
LICENSE=	BSD2CLAUSE

USE_RC_SUBR=	qubes_early_vmconfig qubes_mount_dirs qubes_sysinit qubes_proxy_forwarder

LIB_DEPENDS=	libqubes-rpc-filecopy.so:sysutils/qubes-utils-libs
RUN_DEPENDS=	bash:shells/bash \
		gm:graphics/GraphicsMagick@nox11 \
		rsvg-convert:graphics/librsvg2 \
		gawk:lang/gawk \
		qubes-db>0:sysutils/qubes-db \
		qubes-core-qrexec>0:sysutils/qubes-core-qrexec
BUILD_DEPENDS=	${PYTHON_PKGNAMEPREFIX}wheel>0:devel/py-wheel@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}setuptools>0:devel/py-setuptools@${PY_FLAVOR}

USES=		gmake python localbase:ldflags pkgconfig shebangfix
USE_PYTHON=	pep517
SHEBANG_FILES=	app-menu/qubes-* \
		network/qvm-* \
		qubes-rpc/qubes.* \
		vm-systemd/*.sh \
		init/*

PEP517_INSTALL_CMD=	${PYTHON_CMD} -m installer -d ${STAGEDIR} --no-compile-bytecode ${BUILD_WRKSRC}/dist/qubesagent-${PORTVERSION}-*.whl

CFLAGS+=	-Wno-unused-command-line-argument -Wno-unused-but-set-variable
LDFLAGS+=	-lutil

MAKE_ARGS=	CC=/usr/bin/cc
MAKE_ENV=	CFLAGS='${CFLAGS}'

do-build:
	${MAKE_ENV} ${MAKE_CMD} -C ${WRKSRC}/qubes-rpc ${MAKE_ARGS}
	cd ${BUILD_WRKSRC} && ${SETENV} ${MAKE_ENV} ${PEP517_BUILD_CMD}

do-install:
	${MKDIR} ${STAGEDIR}${PYTHONPREFIX_SITELIBDIR}
	cd ${INSTALL_WRKSRC} && ${SETENV} ${MAKE_ENV} ${PEP517_INSTALL_CMD}
	${SED} -e 's|^|${PYTHONPREFIX_SITELIBDIR}/|' \
		-e 's|^${PYTHONPREFIX_SITELIBDIR}/../../../bin/|bin/|' \
		-e 's|\,.*$$||' \
		${STAGEDIR}${PYTHONPREFIX_SITELIBDIR}/qubesagent-${PORTVERSION}.dist-info/RECORD >> ${_PYTHONPKGLIST}
	${SED} -i '' '1s|^#!/usr/bin/python3|#!${PYTHON_CMD}|' \
		${STAGEDIR}${PYTHONPREFIX_SITELIBDIR}/usr/bin/qubes-vmexec \
		${STAGEDIR}${PYTHONPREFIX_SITELIBDIR}/usr/bin/qubes-firewall

	${INSTALL_SCRIPT} \
		${WRKSRC}/qubes-rpc/qubes-open \
		${WRKSRC}/qubes-rpc/qvm-open-in-vm \
		${WRKSRC}/qubes-rpc/qvm-run-vm \
		${WRKSRC}/qubes-rpc/qvm-sync-clock \
		${WRKSRC}/qubes-rpc/qvm-copy \
		${STAGEDIR}${PREFIX}/bin

	${MKDIR} ${STAGEDIR}/usr/lib/qubes
	${INSTALL_SCRIPT} ${WRKSRC}/app-menu/qubes-session-autostart ${STAGEDIR}${PREFIX}/bin
	${INSTALL_SCRIPT} ${WRKSRC}/vm-systemd/qubes-random-seed.sh ${STAGEDIR}/usr/lib/qubes

	cd ${STAGEDIR}${PREFIX}/bin && \
		${RLN} qvm-copy qvm-move-to-vm && \
		${RLN} qvm-copy qvm-move && \
		${RLN} qvm-copy qvm-copy-to-vm

	cd ${WRKSRC}/qubes-rpc/ && \
		${INSTALL_SCRIPT} \
			prepare-suspend \
			resize-rootfs \
			qfile-agent \
			qopen-in-vm \
			qrun-in-vm \
			qubes-sync-clock \
			tar2qfile \
			vm-file-editor \
			xdg-icon \
			qvm-template-repo-query \
			qvm-copy-to-vm.gnome \
			${STAGEDIR}/usr/lib/qubes

	cd ${STAGEDIR}/usr/lib/qubes && \
		${RLN} qvm-copy-to-vm.gnome qvm-move-to-vm.gnome && \
		${RLN} qvm-copy-to-vm.gnome qvm-copy-to-vm.kde && \
		${RLN} qvm-copy-to-vm.gnome qvm-move-to-vm.kde

	${INSTALL_PROGRAM} ${WRKSRC}/qubes-rpc/qfile-unpacker ${STAGEDIR}/usr/lib/qubes
	chmod 4755 ${STAGEDIR}/usr/lib/qubes/qfile-unpacker

	${INSTALL_PROGRAM} ${WRKSRC}/qubes-rpc/qfile-unpacker ${STAGEDIR}${PREFIX}/bin
	chmod 4755 ${STAGEDIR}${PREFIX}/bin/qfile-unpacker

	${MKDIR} ${STAGEDIR}/etc/qubes-rpc
	cd ${WRKSRC}/qubes-rpc/ && \
		${INSTALL_SCRIPT} \
			qubes.Filecopy \
			qubes.OpenInVM qubes.VMShell \
			qubes.VMRootShell \
			qubes.VMExec \
			qubes.OpenURL \
			qubes.SuspendPre qubes.SuspendPost qubes.GetAppmenus \
			qubes.SuspendPreAll \
			qubes.SuspendPostAll \
			qubes.WaitForSession \
			qubes.DetachPciDevice \
			qubes.Backup qubes.Restore \
			qubes.RegisterBackupLocation \
			qubes.RestoreById \
			qubes.SelectFile qubes.SelectDirectory \
			qubes.GetImageRGBA \
			qubes.SetDateTime \
			qubes.InstallUpdatesGUI \
			qubes.ResizeDisk \
			qubes.StartApp \
			qubes.PostInstall \
			qubes.GetDate \
			qubes.ShowInTerminal \
			qubes.TemplateSearch \
			qubes.TemplateDownload \
			${STAGEDIR}/etc/qubes-rpc


	cd ${STAGEDIR}/etc/qubes-rpc && \
		ln -sf qubes.VMExec qubes.VMExecGUI && \
		ln -sf /dev/tcp/127.0.0.1 qubes.ConnectTCP && \
		ln -sf /dev/tcp/127.0.0.1/8082 qubes.UpdatesProxy

	${INSTALL_SCRIPT} ${WRKSRC}/network/qvm-connect-tcp ${STAGEDIR}${PREFIX}/bin
	${MKDIR} ${STAGEDIR}/usr/lib/qubes/init
	cd ${WRKSRC}/init && ${COPYTREE_BIN} . ${STAGEDIR}/usr/lib/qubes/init

	${INSTALL_SCRIPT} \
			${WRKSRC}/package-managers/upgrades-installed-check \
			${WRKSRC}/package-managers/upgrades-status-notify \
			${STAGEDIR}/usr/lib/qubes

	${INSTALL_SCRIPT} \
		${WRKSRC}/vm-systemd/qubes-early-vm-config.sh \
		${WRKSRC}/vm-systemd/mount-dirs.sh \
		${WRKSRC}/vm-systemd/bind-dirs.sh \
		${STAGEDIR}/usr/lib/qubes/init

	${INSTALL_DATA} \
		${FILESDIR}/qubes-lib/pf.conf \
		${STAGEDIR}/usr/lib/qubes

	${INSTALL_DATA} \
		${FILESDIR}/devd/qubes.conf \
		${STAGEDIR}${PREFIX}/etc/devd

	${INSTALL_DATA} \
		${FILESDIR}/pkg.conf.templatevm \
		${STAGEDIR}${PREFIX}/etc
	
	${INSTALL_DATA} \
		${FILESDIR}/fstab \
		${STAGEDIR}/etc

	${INSTALL_SCRIPT} \
		${FILESDIR}/qubes-lib/resize-rootfs \
		${FILESDIR}/qubes-lib/qubes-xorg-wrapper \
		${FILESDIR}/qubes-lib/setup-ip \
		${FILESDIR}/qubes-lib/sysinit \
		${STAGEDIR}/usr/lib/qubes

	${MKDIR} ${STAGEDIR}/var/lib/qubes

.include <bsd.port.mk>
