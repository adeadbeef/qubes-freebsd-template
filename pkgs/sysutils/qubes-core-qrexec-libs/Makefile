PORTNAME=	qubes-core-qrexec-libs
DISTVERSION=	4.2.8
CATEGORIES=	sysutils

USE_GITHUB=	yes
GH_ACCOUNT=	QubesOS
GH_PROJECT=	qubes-core-qrexec
GH_TAGNAME=	v${DISTVERSION}

MAINTAINER=	_deadbeef@tuta.com
COMMENT=	Libs for qubes-qrexec
WWW=		https://qubes-os.org
LICENSE=	BSD2CLAUSE

LIB_DEPENDS=	libvchan-xen.so:sysutils/qubes-libvchan-xen

BUILD_DEPENDS=	qubes-libvchan-xen>0:sysutils/qubes-libvchan-xen \

USES=		gmake localbase:ldflags pkgconfig

MAKE_ARGS=	CC=/usr/bin/cc

do-build:
	${MAKE_CMD} -C ${WRKSRC}/libqrexec all ${MAKE_ARGS}

do-install:
	${INSTALL_LIB} -C ${WRKSRC}/libqrexec/libqrexec-utils.so ${STAGEDIR}${PREFIX}/lib
	${INSTALL_LIB} -C ${WRKSRC}/libqrexec/libqrexec-utils.so.3 ${STAGEDIR}${PREFIX}/lib

.include <bsd.port.mk>
