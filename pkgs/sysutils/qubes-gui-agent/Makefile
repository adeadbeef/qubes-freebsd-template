PORTNAME=	qubes-gui-agent
DISTVERSION=	4.3.21
CATEGORIES=	sysutils

USE_GITHUB=	yes
GH_ACCOUNT=	QubesOS
GH_PROJECT=	qubes-gui-agent-linux
GH_TAGNAME=	v${DISTVERSION}

MAINTAINER=	_deadbeef@tuta.com
COMMENT=	The Qubes GUI agent that needs to be installed in VM in order to provide the Qubes fancy GUI.
WWW=		https://qubes-os.org
LICENSE=	BSD2CLAUSE

USE_RC_SUBR=	qubes_gui

LIB_DEPENDS=	libunistring.so:devel/libunistring \
		libqubesdb.so:sysutils/qubes-db
BUILD_DEPENDS=	${LOCALBASE}/include/qubes-gui-protocol.h:devel/qubes-gui-common \
		${LOCALBASE}/include/qubes-xorg-tray-defs.h:devel/qubes-gui-common \
		${LOCALBASE}/include/unistr.h:devel/libunistring \
		${LOCALBASE}/include/qubesdb-client.h:sysutils/qubes-db \
		xorg-server-headers>0:devel/xorg-server-headers
RUN_DEPENDS=	qubes-core-qrexec>0:sysutils/qubes-core-qrexec \
		qubes-core-agent>0:sysutils/qubes-core-agent
		
# BUILD_RUN_DEPENDS=	xorg-server>0:x11-servers/xorg-server
#

USES=		gmake localbase:ldflags pkgconfig xorg
USE_XORG=	x11 xcomposite xdamage xcursor

CFLAGS+=	-isystem /usr/include/signal.h
# LDFLAGS+=	

MAKE_ARGS=	CC=/usr/bin/cc
MAKE_ENV=	CFLAGS='${CFLAGS}'

do-build:
	# CFLAGS='-I. -I$(INCLUDEDIR)/vchan-xen/ -I../include -I$(INCLUDEDIR) -I/usr/local/include -I$(CURDIR)/qubes-gui-common/include -Wall -Wextra -Werror -Wno-unused-parameter -Wno-missing-field-initializers -Wno-sign-compare -Wno-unused-variable -Wno-unused-but-set-variable -fPIC' \
	${MAKE_ENV} ${MAKE_CMD} -C ${WRKSRC} \
		gui-agent/qubes-gui \
		gui-agent/qubes-gui-runuser \
		xf86-input-mfndev/src/.libs/qubes_drv.so \
		xf86-video-dummy/src/.libs/dummyqbs_drv.so \
		xf86-qubes-common/libxf86-qubes-common.so \
		${MAKE_ARGS}

# do-install:
# 	${MKDIR} ${STAGEDIR}/usr/bin
# 	${INSTALL_SCRIPT} \
# 		${WRKSRC}/gui-agent/qubes-gui \
# 		${WRKSRC}/gui-agent/qubes-gui-runuser \
# 		${WRKSRC}/appvm-scripts/usrbin/qubes-session \
# 		${WRKSRC}/appvm-scripts/usrbin/qubes-run-xorg \
# 		${WRKSRC}/appvm-scripts/usrbin/qubes-run-xephyr \
# 		${WRKSRC}/appvm-scripts/usrbin/qubes-start-xephyr \
# 		${WRKSRC}/appvm-scripts/usrbin/qubes-run-x11vnc \
# 		${WRKSRC}/appvm-scripts/usrbin/qubes-change-keyboard-layout \
# 		${WRKSRC}/appvm-scripts/usrbin/qubes-set-monitor-layout \
# 		${STAGEDIR}/usr/bin
#
# 	${MKDIR} ${STAGEDIR}/etc/qubes/post-install.d
# 	${INSTALL_SCRIPT} ${WRKSRC}/appvm-scripts/etc/qubes/post-install.d/20-qubes-guivm-gui-agent.sh \
# 		${STAGEDIR}/etc/qubes/post-install.d
#
# 	${INSTALL_LIB} \
# 		${WRKSRC}/xf86-qubes-common/libxf86-qubes-common.so \
# 		${WRKSRC}/xf86-input-mfndev/src/.libs/qubes_drv.so \
# 		${WRKSRC}/xf86-video-dummy/src/.libs/dummyqbs_drv.so \
# 		${STAGEDIR}${PREFIX}/lib
#
# 	${INSTALL_DATA} \
# 		${WRKSRC}/appvm-scripts/etc/X11/xorg-qubes.conf.template \
# 		${WRKSRC}/appvm-scripts/etc/X11/xorg-qubes-x11vnc.conf.template \
# 		${STAGEDIR}/etc/X11
#
# 	${INSTALL_SCRIPT} \
# 		${WRKSRC}/appvm-scripts/etc/profile.d/qubes-gui.sh \
# 		${WRKSRC}/appvm-scripts/etc/profile.d/qubes-gui.csh \
# 		${STAGEDIR}${PREFIX}/etc/profile.d
#
# 	ln -sf ${STAGEDIR}${PREFIX}/bin/qubes-set-monitor-layout \
# 		${STAGEDIR}/etc/qubes-rpc/qubes.SetMonitorLayout
# 	ln -sf ${STAGEDIR}${PREFIX}/bin/qubes-start-xephyr \
# 		${STAGEDIR}/etc/qubes-rpc/qubes.GuiVMSession
#
# 	${INSTALL_SCRIPT} \
# 		${WRKSRC}/window-icon-updater/icon-sender \
# 		${WRKSRC}/appvm-scripts/usr/lib/qubes/qubes-gui-agent-pre.sh \
# 		${WRKSRC}/appvm-scripts/usr/lib/qubes/qubes-keymap.sh \
# 		${WRKSRC}/appvm-scripts/usr/lib/qubes/qubes-xorg-wrapper \
# 		${WRKSRC}/appvm-scripts/usr/lib/qubes/gtk4-workarounds.sh \
# 		${STAGEDIR}/usr/lib/qubes
#
# 	${INSTALL_DATA} \
# 		${WRKSRC}/appvm-scripts/etc/xdgautostart/qubes-keymap.desktop \
# 		${WRKSRC}/appvm-scripts/etc/xdgautostart/qubes-qrexec-fork-server.desktop \
# 		${WRKSRC}/window-icon-updater/qubes-icon-sender.desktop \
# 		${WRKSRC}/appvm-scripts/etc/xdgautostart/qubes-gtk4-workarounds.desktop \
# 		${STAGEDIR}${PREFIX}/etc/xdg/autostart

.include <bsd.port.mk>
