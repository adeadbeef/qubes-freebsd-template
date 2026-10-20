PORTNAME=	qubes-core-qrexec
DISTVERSION=	4.2.8
CATEGORIES=	sysutils

USE_GITHUB=	yes
GH_ACCOUNT=	QubesOS
GH_PROJECT=	qubes-core-qrexec
GH_TAGNAME=	v${DISTVERSION}

MAINTAINER=	_deadbeef@tuta.com
COMMENT=	The Qubes qrexec files for qube
WWW=		https://qubes-os.org
LICENSE=	BSD2CLAUSE

LIB_DEPENDS=	libqrexec-utils.so.3:sysutils/qubes-core-qrexec-libs \
		libvchan-xen.so:sysutils/qubes-libvchan-xen
RUN_DEPENDS=	${LOCALBASE}/etc/rc.d/qubesdb:sysutils/qubes-db

USE_RC_SUBR=	qubes_qrexec_agent
USES=		gmake localbase:ldflags pkgconfig

MAKE_ARGS=	CC=/usr/bin/cc

do-build:
	${MAKE_CMD} -C ${WRKSRC}/agent qrexec-agent qrexec-fork-server qrexec-client-vm ${MAKE_ARGS}

do-install:
	${INSTALL_PROGRAM} ${WRKSRC}/agent/qrexec-agent \
		${WRKSRC}/agent/qrexec-client-vm \
		${WRKSRC}/agent/qrexec-fork-server \
		${STAGEDIR}${PREFIX}/bin
	${MKDIR} ${STAGEDIR}/usr/lib/qubes/
	${INSTALL_SCRIPT} ${WRKSRC}/agent/qrexec-client-vm \
		${WRKSRC}/lib/qubes-rpc-multiplexer \
		${STAGEDIR}/usr/lib/qubes/

.include <bsd.port.mk>
