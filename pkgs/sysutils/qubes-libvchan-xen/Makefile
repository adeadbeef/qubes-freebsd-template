PORTNAME=	qubes-libvchan-xen
DISTVERSION=	4.2.8
CATEGORIES=	sysutils

USE_GITHUB=	yes
GH_ACCOUNT=	QubesOS
GH_PROJECT=	qubes-core-vchan-xen
GH_TAGNAME=	v${DISTVERSION}

MAINTAINER=	_deadbeef@tuta.com
COMMENT=	Qubes vchan libraries
WWW=		https://qubes-os.org
LICENSE=	BSD2CLAUSE

LIB_DEPENDS=	libxenvchan.so:sysutils/xen-libs \
		libxenctrl.so:sysutils/xen-libs \
		libxenstore.so:sysutils/xen-libs
BUILD_DEPENDS=	xen-libs>0:sysutils/xen-libs

USES=		gmake localbase:ldflags pkgconfig

CFLAGS+=	-DHAVE_XC_DOMAIN_GETINFO_SINGLE

do-install:
	${MKDIR} ${STAGEDIR}${PREFIX}/include/vchan-xen/ ${STAGEDIR}${PREFIX}/lib/pkgconfig/
	cd ${WRKSRC}/vchan/ && \
		${INSTALL_DATA} libvchan.h ${STAGEDIR}${PREFIX}/include/vchan-xen/ && \
		${INSTALL_DATA} vchan-xen.pc ${STAGEDIR}${PREFIX}/lib/pkgconfig/ && \
		${INSTALL_LIB} libvchan-xen.so.1 ${STAGEDIR}${PREFIX}/lib
	${RLN} ${STAGEDIR}${PREFIX}/lib/libvchan-xen.so.1 ${STAGEDIR}${PREFIX}/lib/libvchan-xen.so
	${RLN} ${STAGEDIR}${PREFIX}/lib/pkgconfig/vchan-xen.pc ${STAGEDIR}${PREFIX}/lib/pkgconfig/vchan.pc

.include <bsd.port.mk>
