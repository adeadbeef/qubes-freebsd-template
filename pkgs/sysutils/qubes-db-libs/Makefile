PORTNAME=	qubes-db-libs
DISTVERSION=	4.2.8
CATEGORIES=	sysutils

USE_GITHUB=	yes
GH_ACCOUNT=	QubesOS
GH_PROJECT=	qubes-core-qubesdb
GH_TAGNAME=	v${DISTVERSION}

MAINTAINER=	_deadbeef@tuta.com
COMMENT=	QubesDB tools
WWW=		https://qubes-os.org
LICENSE=	BSD2CLAUSE

USES=		gmake localbase:ldflags pkgconfig

CFLAGS+=	-Wno-unused-command-line-argument -include string.h
MAKE_ARGS=	SYSTEMD=0
MAKE_ENV=	CFLAGS='${CFLAGS}'

do-build:
	# TODO: do i really need APPEND_LDFLAGS?
	${MAKE_ENV} ${MAKE_CMD} -C ${WRKSRC}/client libqubesdb ${MAKE_ARGS} APPEND_LDFLAGS='-Wl,-soname,libqubesdb.so'

do-install:
	${INSTALL_LIB} -C ${WRKSRC}/client/libqubesdb.so* ${STAGEDIR}${PREFIX}/lib
	${MAKE_CMD} -C ${WRKSRC}/include install INCLUDEDIR=${STAGEDIR}${PREFIX}/include

.include <bsd.port.mk>
