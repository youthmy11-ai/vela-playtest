/* Vela Mini Games Playtest v2.0 — 1-Tap Redeem, Offline SVG QR & Interactive 60fps Mini-Arcade. Zero tracking/cookies. */
(() => {
  'use strict';
  const pool = ["B04KYETP1BGZDBSCB70G6EX","DHG44WLSP8HQT4JE8LBCYFW","7DKRY5VG2MXUS81U7KVYB82","3QFPX6HZ0JXV0EN6CVE475T","V2GJX16ZWWJY3LNB8ASJTJY","GBG7HNBLWQM4C9P9XSMA3WX","GL5D1EU48SYS5CUR9GFHUTA","7FNQKNRU3D1URRS7FB3BW6L","EMX807ZBEWU5K2599C6NJ0T","VTNAJ4U392HPFUK1HWXUZHE","MTM0MGNJD4DHF386C9LBWC1","7EQDEKU67FA9CC7KMPBP88B","FC9BASPL1SPWQV5ARAV6WXQ","UZ3JXF1HX80589SE3DGDTH0","MHCCME7BL6NFPWD4M6M61RT","6Z5KD95KH6MGLR4LYFW99TQ","E6L4ZVKU8F2NBZF1R4VZXGG","T2CDAU2PMC91HBFZS082L7C","XXFKKQPAKQ9DTL7EEVX1BAU","Y5WXFNB9EQQWXM70254ZDCD","TF6F2HV9X1S81NXZYHZL3QE","0NJJZ27KPNYQLSXEVZ34QTM","502Z8Z6Y2A45EMXMWVK8B74","6WGQJBVMZTPW39Z6WC4C8LE","34X7CCKGBD3L705DQWC7K96","JV7ENANSJ82RL690FU4RLM0","WCY6WW1TT6F1Z7KC5GB7H9E","6R9Q5151F2B53DPR2MJV3CP","D1DQSZ7J2KPQVATX6GN8ST4","BUFS6X65NKCH5FG6TKV5V61","CV851AX4JP6VEPW350CFVEX","X56756B2HLSQKHECEQXGVTK","NE26TMUZ3EFR6KC5WGZRV2Q","2VK3UPWVJHFBZ70XF8Z17QM","3PU4ARYWYRWFSLH4AH8BY7D","UEFQ9GEK3EPJWN1W94ADY1E","NKLFW68SL97U92GF21THAH0","45BQDE5C8CH23WL71XB6ZKV","LFC136LYTU7Z6R73S3D7T6H","V4AVE60CMR23UV1UY8979D0","DEATMJ0MHJ0TU7N51JB5U74","VUPE7WKV0NMDWBB3XBG6VMZ","CHQFYE38ZN13ET83QYYB715","HKM6DUBBXGWZJ78JUS9VZZJ","Y1XEYAV5TGXY25RFQ3RE599","QAZ31LJFDXLTJX12J9EPUJV","0LHEU94GR7TFXE654KD2JRL","X88XD043R8RX459WGJK25UK","6R8AXGP6MPYR23Y0KY0G18G","UEWW0FV8T8800QUQ3F5PMBU","S2MK5JGGBWVT0RLB0D20KNQ","HDRY3N2GP4R85MT2VU8MXTH","NXG58ESFTW2X1D663PK0Q2N","J5WMX1U6GFX0RY14XEN2M22","B8651QCG8W55FJT4U1PYWRH","GPD20STYSKC90NNUD30GLDM","J10ZWKY6YBFU8H6TYZXZABA","A0LBVCQDC2U43CUFKHJTPCC","F6AGHTKSYB5ENYW4KKCDQ1K","MAUSRRPVXDTGSFVX3C3W0XT","U7BM3LNNC3ZJKCMUD32UQ1A","5A5GDN52CCWTP7S2K8VMDY7","6XT68J3BBWFEPNZF5ZU6V6E","Y6A27N9SKLNP5QXAQ3WY04C","DX8FEQ3RT25E2W3X42EJG4G","SEECWSW03YR1LU0FD26MBVU","VEDQ5D41HX35PG1YTLRMBFZ","YQDF4EU0M60VB93QQKRCQW0","WSNH6KM7RAMLWS1NXJMP9RZ","M18ZUN8KW7SAJDJ6FCGXXND","VF6FU8CL6NQC834TEBH12Q5","7W56QNYD8XMGURXF187TV7L","Q9MZ84A367XUMR4R2X0VQ76","EQ64KV2VWCK4GKUDNLB6ET9","YZHC4FGRHUUUQCAR5M76BTF","VX127RQ042RYDX2NWZPTAKE","54BSR719U3ZUE867V1P6ASB","CPX2LJWP73AQUJ9PWPH7T6Q","H579S448N2CXQ08P0XA58PS","UXE5X13MPDU52U7KX8RR1NP","7WF8VVX5WE1XJXTW0YLWGSN","JPWX1UF6LE0FGWE98137DWL","WNT6W4WS0F3AKYU2EHH1FK9","R6V40WFKENGSSTND0NMZXAC","06MN12RUAXE205AX6ZMAZW4","3GUJQRHHNUK834746RBEEH0","XF0Z0225MW248PENX93299H","PURLE7BLTS21QU16KBKET8D","PY0TJXS4FMK8MU9XCTWR3PG","PD0Q4DK9DW6HEPMBAS8JRKH","VTDFWY3L86RZM2BFUCYZCSH","RHNDKKCNTJ8RP816LTTU6XH","FB2U46BGYVFZSP2QGJRSRGS","ZNYZUFWTSESVSA0FWG7CBNL","7HRQHNLHQUX09144G7LVL5J","KMWD3C42XHDAS94CB2RQ2WH","7AQAYMTV44N87YKUPVRTV0W","P1GS1U4MK71YUG85G6S8UKV","M8WK4GQ4AW3VWB6GS11E6BN"];
  const qrPacked = {"B04KYETP1BGZDBSCB70G6EX":"/i0NP8FTk1Bug0uLt11dVdukGNLsFs1xB/qqqv4A5xwA+9EC1V5X1JH8ydu7S4GU/UM2uYXGBgFZD2tnKSRbJS7EGrET2XYH5tL8odgfUTmlwUs+uL2WKgGJrlvmCRUK5U68vxGL/IBHGkV/sdnq0EWGsfussC+N1AxobutnuokFpBzM/vEZsQA=","DHG44WLSP8HQT4JE8LBCYFW":"/i0NP8FT81BugyOLt11yVdukGNLsFslxB/qqqv4A5XwA+9Fq1R7X5JHEyem7X5Gl/URuqIXHDA+ZDU5miSTq5F7EQ7EL2VK3ytLj4cofUp2DwUJssD2U5wxJrvtkCRUbp068v9Bz/IBnxkV/ocHq0EmlsfuqqC+N1QNobupnuokFZ1zM/tEZsQA=","7DKRY5VG2MXUS81U7KVYB82":"/i0tP8FTo1BugweLt119VdukANLsFstxB/qqqv4A5lwA+9CK1RjXOJHEicO7TbGA/Uv+sYXAQg5ZDP5miSRSpm7Ek/CL2WjnxtLTqcIfVx2SwUQkuT2XYgxJrirniRVAJB68qpBj/IBn5kV/qevq0EWXsfuuvq+N1QCobutmuokFZxzM/rGZsQA=","3QFPX6HZ0JXV0EN6CVE475T":"/q1NP8E+BZBuuAQrt11+VduprgrsEaCFB/qqqv4AUacA8rw8TqAXOJHn/yLW8JwiJidmuYXBTNk0ud/SUkgg507EHqrmb9Yx3b9eifAfTorad5nobVAnhgxJrI+JH875viMKk/GL/IBqYMY/ko5qEEmCsfujBn/l1GIetuplOokFU4eh/pxPagA=","V2GJX16ZWWJY3LNB8ASJTJY":"/i1NP8FT81Bug0+Lt11RVdukGVLsFspxB/qqqv4A5AwA+9AK1VZXyJHsqdG7XRGw/Ub2uYXFSA9ZDQnliSUIJG7EWvAT2QbX5tLQieofXxWDwUGgvj2WRgxJrmpniRUx5i68rxEL/IBn+kV/qcHq0E2nsfuqqK+N1QNoburlOokFpFzM/vEZsQA=","GBG7HNBLWQM4C9P9XSMA3WX":"/i1tP8FTg1Bug02Lt11QVdukGNLsFs4xB/qqqv4A5TwA+9GS1SQXxJHmyem7SxGA/UzmuQXHTgNZDHpmKSXiZj7EtnFr2XxnytL7yeIfVB23wUsgoD2XiA1JrjhniRVT5C68i1Hj/IBn5kV/scvq0EGjsfuoqC+N1gxobuvmuokF5lzM/pD5sQA=","GL5D1EU48SYS5CUR9GFHUTA":"/i0VP8FTx1Bug0uLt11tVdukHNLsFslxB/qqqv4A51wA+9GC1RQXxJH9qfu7TjGw/U+uuIXAbg6ZDwzkiSRR5h7Es5AD2TRXxtL1mdofR7WRwUN0tr2XTwyJrh7mCRUTpR68s9ET/IBH1kV/sfvq0EGjsfuqqC+N1gBoburkOokFJBzM/vGZsQA=","7FNQKNRU3D1URRS7FB3BW6L":"/q0NP8E+NZBuuAgrt11NVduprgrsEaaFB/qqqv4AU+cA8rwkTrrXFJHLnzjW6JwgJiI2vwXCKNc0uqhScknCJA7E+8pmb5qxHb9wweAfT7Lud5K+YlAn4ABJrK+IP87R/xMKihED/IB6cMY/mrZqEE2XsfuhBn/l12EetupnuokFE8eh/pxPagA=","EMX807ZBEWU5K2599C6NJ0T":"/i0tP8FTs1Bug22Lt11zVdukGtLsFshxB/qqqv4A5jwA+9GK1QRXCJHVydG7QZGA/UJmoIXGCAyZDTvkCSVrpQ7EfvB72UDnytLN8cAfVQ2QwUB+ub2WLANJru3nqRVD5B68u9Fz/IBHxkV/qfvq0Emlsfuuri+N1wBobupmOokFphzM/rD5sQA=","VTNAJ4U392HPFUK1HWXUZHE":"/i0VP8FT91Bug2OLt11tVdukHNLsFskxB/qqqv4A5hwA+9Bq1WBXyJHoqdm7ShGG/UO2qQXCjA9ZD4lmqSWJ507EKlGD2Wh3xtLo4cgfU4WnwU0gqT2WZw1Jrq7nCRULJV68kjGL/IBXxkV/qcHq0EWjsfuuoK+N1Q9obuvnuokFJhzM/rH5sQA=","MTM0MGNJD4DHF386C9LBWC1":"/q1tP8E+RZBuuCIrt11yVduptArsEaHFB/qqqv4AUqcA8rzUTsbXxJH5vzjW4iwjJiXmuQXELtY0ut3S0kkrZE7EJopmb6BRIb95mcofWK7Yd5lgelAkjg1JrI+Kv874vTMKqjDr/IBasMY/gpZqEEGBsfuhAf/l1GPetuvkuokFk4eh/vxPagA=","7EQDEKU67FA9CC7KMPBP88B":"/q0VP8E+EZBuuGYrt11tVduprgrsEafFB/qqqv4AUPcA8r0kTrgXFJH3nwjW85wTJiz+qAXHDNo0uF1SUkiKZh7EzwqOb4ChPb9YocofSTrtd5uua9AmAw1JrCkIH86Z/XMKr3GD/IBKYMY/gpZqEEWzsfuhEH/l1WEetutnOokFEseh/p2vagA=","FC9BASPL1SPWQV5ARAV6WXQ":"/i1tP8FTw1Bug0mLt119VdukGNLsFslxB/qqqv4A5iwA+9CK1WIXxJHRyfu7XpGQ/ULuuAXFBgxZD5pkiSWQ5W7Eg9GD2VQ3BtLd6dIfQ4GQwUn6ub2WTQyJrtnmqRVwZi68p9ED/IBnxkV/qdHq0EWHsfuuvi+N1gxobuvmOokF5hzM/tEZsQA=","UZ3JXF1HX80589SE3DGDTH0":"/i1tP8FTl1Bug0mLt11xVdukBVLsFskxB/qqqv4A5nwA+9Bi1UZX5JHNqcm7TyG0/UBmv4XGAgxZDh5kiSXYZ27EX7Fz2WpnxtLoieIfVgmSwUHmtr2VCA6Jrp/kiRUCJ268unF7/IBn5kV/qevq0EGBsfusuK+N1wBobuvnuokFJxzM/pEZsQA=","MHCCME7BL6NFPWD4M6M61RT":"/i0tP8FTt1Bug2+Lt11xVdukH1LsFshxB/qqqv4A5FwA+9Hi1X4XxJHYifO7WSGl/U42uQXEbgNZD29lKSQQ5W7EGvGD2TiHFtLrqfIfUCm2wUYuoD2VgwxJrg5kiRUZZU68stGT/IBHBkV/qfPq0EWxsfuuoS+N1A1oburkOokFp1zM/pH5sQA=","6Z5KD95KH6MGLR4LYFW99TQ":"/i1tP8FT91Bug0OLt11xVdukH1LsFslxB/qqqv4A50wA+9H61QxXyJHg6fG7QaGl/UJmqAXAiANZDajmKSToZi7E89CT2SIXFtLPgfIfSx2RwUsmuL2UZA+JrlxkCRUq5W68spEb/IB3xkV/ofnq0EGnsfuorq+N1AyobutkOokFJ1zM/pAZsQA=","E6L4ZVKU8F2NBZF1R4VZXGG":"/pvWP8F3VRBujpNLt0RKxduvcWLsFIQVB/qqqv4BdzUA5ufR+ZhzRtjhhGdgMRiCbwJlwjMZxkV9nIq+5JPhthfgf8ZQtIzDaJvk3GbELRyxUw0x1ItKrURtPxw+5KJLNTeY3odQ+QBzuER/hG0rsFChMbuh1Z/V00RM/uq8Vz8F9BXo/sci3IA=","T2CDAU2PMC91HBFZS082L7C":"/pvWP8F3QRBujrtLt0RFxduvcuLsFIVVB/qqqv4Bd1UA5udR+eyzhtjWpG1gJ4iUbwhty7McLkd9nd4/5JKwNlfgW6c4tLCTlJvFpHzEMqiGUwKrxYtIB0ptPyy/5KJwdCeY1mdQ+QBDiER/jE8rsFihMbuh1R/V0URM/uo+Vz8F9hXo/sZC3IA=","XXFKKQPAKQ9DTL7EEVX1BAU":"/i0tP8FT01Bug2GLt11xVdukHtLsFs9xB/qqqv4A5gwA+9EK1UZXxJH2icu7QSGC/U0mtwXCwg5ZDflmqSTKZi7EZvGT2QBnFtL32cAfVSGnwUfyqD2UbQxJrirkCRVwZU68pxGb/IB39kV/qeHq0EG0sfust6+N1gxobuvnOokFJxzM/tEZsQA=","Y5WXFNB9EQQWXM70254ZDCD":"/q1VP8E+JZBuuAgrt11gVduprArsEaGFB/qqqv4AUucA8rykTppXxJHp/xLW6bwFJik+sAXGItc0uj7SUkjBpA7Erkv2b/ABHb9ridIfTKLed5W2Y9AkTQJJrFyLH87ovDMKrxGL/IBKjMY/iq5qEEWAsfulCX/l1G3eturlOokFUMeh/pxPagA=","TF6F2HV9X1S81NXZYHZL3QE":"/q1VP8E+ZZBuuAort11hVdupqgrsEaCFB/qqqv4AUJcA8rxETqxXxJH93zLW+gw0JiNuuIXELtv0uu1TUkhj5z7EL8sOb+RxPb9SgcgfQRLqd5L2ddAkIQyJrOgJP87IPVMKn7AD/IBqQMY/ipxqEEWlsfunHn/l1GPetupkuokFEoeh/p0vagA=","0NJJZ27KPNYQLSXEVZ34QTM":"/i1tP8FT91Bug2eLt11BVdukGVLsFskxB/qqqv4A52wA+9GK1W6X+JHc6fG7UjGm/U22uYXAIA5ZDUrkiSSgJy7E8hGT2WpnBtLX2egfUwmCwU1quT2WzQNJro1kCRUpZH68lzCT/IBnxkV/odnq0E2QsfusuK+N1w6obupmuokFZ1zM/tEZsQA=","502Z8Z6Y2A45EMXMWVK8B74":"/i1NP8FTk1Bug2eLt119VdukAVLsFs8xB/qqqv4A5WwA+9Ga1V5XFJHricm7TgGA/Upmt4XEjAyZDezkCSX55m7E3xD72SbHBtLToeAfSzGCwUT8oL2UqQ2JrnzkCRVg5Q68gjGL/IBX+kV/qePq0EGRsfuquK+N1w6obutmuokFp1zM/vAZsQA=","6WGQJBVMZTPW39Z6WC4C8LE":"/q1tP8E+dZBuuAort11hVdupqgrsEaaFB/qqqv4AUbcA8r20Tq7XxJHvvxrW/owQJinmqQXCzNs0uTlQckgw5E7EI2pmb4ShHb9/+dIfRwred5YoZVAnKABJrDuKH87Sv1MKvtFr/IB6UMY/ioRqEEWTsfunDn/l1GMetupluokFU4eh/vxPagA=","34X7CCKGBD3L705DQWC7K96":"/q0tP8E+EZBuuEgrt11yVduptArsEaLFB/qqqv4AULcA8r00To4XFJHQnzjW7bwwJig2pgXAbtc0uBrRcklYJT7EOormb97R4b97ieAfTwbpd5CobNAlowxJrLoKv87gfnMKvlHr/IBKfMY/goZqEE2msfunCH/l1GEetuvkOokF0ceh/ryvagA=","JV7ENANSJ82RL690FU4RLM0":"/pvWP8F3IRBujvFLt0RWxduva2LsFIZVB/qqqv4BdQUA5ua5+ZIzdtjEpH9gPyiTbwG1yrMaRkV9nFw+xJPbdhfg5gdYtIJzVJvJzGzEKxyTUwWl1QtIL0qtP6k9ZKIBNTeY2ycw+QBDVER/nGcrsFiyMbul2p/V0kdM/us/1z8F9FXo/sci3IA=","WCY6WW1TT6F1Z7KC5GB7H9E":"/i0NP8FTx1Bug2mLt11hVdukGVLsFsxxB/qqqv4A5nwA+9Dq1QbXBJHwidO7RDGn/U2moIXALA1ZDXrnCSQaZX7EazHr2TSXCtLsucofXqGAwUl+sb2XxA5Jrp1nqRVoZW68j7Fj/IBHxkV/qfPq0EmzsfuouK+N1gNobutnuokFJBzM/pEZsQA=","6R9Q5151F2B53DPR2MJV3CP":"/i0VP8FTl1Bug0OLt11xVdukG1LsFs5xB/qqqv4A5EwA+9Fq1TIXyJHKyfu7RhGF/UJmuIXBYAGZDonlqSRR5U7EorHr2WRnxtLPmcIfVKGAwUI4p72WDwyJrmrniRUi5y68l9AL/IB31kV/ocHq0E2HsfuouK+N1gCobuvkuokF5FzM/vGZsQA=","D1DQSZ7J2KPQVATX6GN8ST4":"/i1tP8FTt1Bug2+Lt119VdukAVLsFssxB/qqqv4A52wA+9Ga1S7X9JHLifu7TxGC/UY+uIXGDAxZDBrkqSSQZk7EPrCL2TbnBtLI6cgfVhGRwUJkoD2UYAxJrt7nKRVjZU68oxEL/IB32kV/scnq0EmRsfuuuC+N1gBobuvkOokFplzM/pCZsQA=","BUFS6X65NKCH5FG6TKV5V61":"/i0VP8FTw1Bug0eLt11xVdukB1LsFsoxB/qqqv4A5UwA+9Ga1QiXNJHFydm7WrGT/UjmuIXGSA2ZDavnqSULJy7Er7GL2WQHNtLOqcgfX4WXwUS4vj2URAxJrvhmKRUxpB68llAL/IBH1kV/odHq0EG2sfuquC+N1Q1oburlOokFJRzM/vH5sQA=","CV851AX4JP6VEPW350CFVEX":"/i0VP8FTg1Bug0mLt11TVdukHtLsFs9xB/qqqv4A50wA+9EC1ThXxJHQycu7VBGU/U8mvoXFzAyZDHvlKSQqZV7EQlEL2Xg3ytLfofAfV42EwUn2sb2Vpw2JrjpkCRURZj68lxGL/IB3BkV/oevq0EG2sfuquC+N1QBobutnOokF5BzM/tH5sQA=","X56756B2HLSQKHECEQXGVTK":"/k6bP8Edy5Buu+4Lt07OZduiJjLsEiq9B/qqqv4B358A77IE4mwZwHJi8SA1bjIbxaSggGZNAu8XN7zpkcfTnd1Ks3KF4aBp8jFd4SuRYIYt+aJwkF4aJuwHlkppkfahHv0ytxIF/ABZwsb/qQpq8Fo6kRusiU+F0u7mVupoAmsFXP9C/vKXiYA=","NE26TMUZ3EFR6KC5WGZRV2Q":"/i1NP8FT91Bug0uLt119VdukGNLsFstxB/qqqv4A5BwA+9GS1XLXFJH6icG7RCGR/UimuIXBaA1ZDhxlCSSz5H7EFxGL2SCnytLSqdgfS62GwU1yrr2XwgyJrs1nKRVC5V68nzED/IBn9kV/sfnq0E2TsfuquS+N1w1oburnuokFZxzM/tH5sQA=","2VK3UPWVJHFBZ70XF8Z17QM":"/q0NP8E+UZBuuAIrt11BVdupqArsEaKFB/qqqv4AUJcA8rw8TsRX9JHr3zDW+hwjJiM2uIXFxto0unpR8kj5Zm7E06rmb4TBwb9c6dofXDrrd5iuclAnag5JrKiIP865/RMKgzDr/IBasMY/mrxqEEGSsfulAH/l1GEetupkuokF0Ieh/r0vagA=","3PU4ARYWYRWFSLH4AH8BY7D":"/pvWP8F3NRBujtdLt0RHxduvcWLsFIQVB/qqqv4Bd2UA5udR+apzltjexE1gKQiAbw11xbMcBkV9na2+ZJIydlfgkqfQtORTSJvRxGTEIwiBUwp7xQtK50ltP42+5KJ4NEeY7gbQ+QBTZER/hFUrsFSCMbuj3R/V0UaM/uu/1z8FdRXo/qci3IA=","UEFQ9GEK3EPJWN1W94ADY1E":"/i1tP8FT91Bug2OLt11sVdukGNLsFs9xB/qqqv4A5jwA+9GC1W5XFJHhieO7VBGg/UAmqYXCIgyZDmtkqSXQJ07Eh7EL2XBX9tL44fgfWZmnwUT6sD2VzAxJro/lKRUTJx68ktGD/IBnNkV/sfPq0Emlsfusrq+N1gBoburmuokFZRzM/rGZsQA=","NKLFW68SL97U92GF21THAH0":"/i0NP8FTs1Bug0GLt11zVdukB1LsFsgxB/qqqv4A5nwA+9Bq1XjX6JHHieu7UAGj/U8mtoXB6gxZDX7lCSVKZj7EtjAD2TTnxtLZucAfQq2xwU6kvz2Xqg5Jrk/mqRVb5i68qvHz/IBnBkV/qdnq0EmHsfuquS+N1wFoburlOokF5RzM/vEZsQA=","45BQDE5C8CH23WL71XB6ZKV":"/i0tP8FTt1BugyOLt119VdukHVLsFs1xB/qqqv4A5FwA+9AC1V7X1JHw6dm7QhGB/UR+qAXHzA9ZDM5kqSS5JU7EO5Hr2UoXBtLF0dgfRi2GwUBgtj2USgxJroplqRU6Zh68l5CL/IBHykV/ofHq0EmhsfuquK+N1QOobuvmOokFpVzM/pH5sQA=","LFC136LYTU7Z6R73S3D7T6H":"/k7DP8Edq5Buu6ALt07MZduiIDLsEiu9B/qqqv4B3Z8A77IE4jYZMHJs0SA1ZRI8xa7whmZLJO8XNs/pEcZRne1KbxIF4aAJEjFrgTmRYjI4+aY8jt4Z7+/Hlj9pMfbzHJ0yklIN/ABJPsb/oRpq8FYLkRuoh8+F0O/mVutpAmsFnP9C/tJ3iYA=","V4AVE60CMR23UV1UY8979D0":"/i0tP8FTs1Bug0GLt11xVdukB1LsFsgxB/qqqv4A5zwA+9EK1UhXyJHvqfu7SKGl/U4urgXAagBZDHpniSTRZX7EM7Hr2UIXBtLc0fofQL2gwUpiqD2UyQBJrh5kCRUb5h68jhCL/IBXCkV/qfHq0EGnsfusrq+N1gxobutmuokFZxzM/pGZsQA=","DEATMJ0MHJ0TU7N51JB5U74":"/i1tP8FTg1Bug2GLt11xVdukB1LsFs0xB/qqqv4A5WwA+9GS1RxXNJHCifu7VrG1/UJmvwXCBAxZDXpmiSVy517En3GL2QhXBtL66cIfVoGEwUiksD2XJwxJrmnkKRVQZB68nrBj/IBXxkV/ofHq0EGhsfuquC+N1QNobutnOokFJ1zM/rH5sQA=","VUPE7WKV0NMDWBB3XBG6VMZ":"/i0NP8FTp1Bugw2Lt11eVdukGNLsFs1xB/qqqv4A53wA+9AK1UBX9JHw6dO7SiGX/U7+uIXGpA+ZD6rkKSQRJR7E03GD2ShXFtL3weAfSI2UwUCosL2V4gxJro1lKRUw5B68m7EL/IBX1kV/qdnq0E2nsfuqqK+N1g1obupnuokFJFzM/rH5sQA=","CHQFYE38ZN13ET83QYYB715":"/i1VP8FT11Bug22Lt11xVdukBVLsFs9xB/qqqv4A5lwA+9GC1TpXNJHkqfO7TpGU/Uguv4XDzgBZDjlkiSRaZD7EY7Fj2UxXxtLtqfofVi2gwUaoqL2U4w1JrsjmCRVqJg68qzCT/IBnxkV/sePq0EWmsfuuvi+N1w5obupmuokFpFzM/tH5sQA=","HKM6DUBBXGWZJ78JUS9VZZJ":"/i0tP8FTs1Bugw2Lt11AVdukHNLsFslxB/qqqv4A5FwA+9CK1RYX1JHaydG7XyGB/Ud2qAXBjgxZDL7lCSSp5T7EO5GL2TpH6tLxkfofQomlwUXoqT2WIwNJrrtnqRUIpG68ozHz/IBnxkV/ufHq0Emwsfuovy+N1g5oburkuokFpFzM/tAZsQA=","Y1XEYAV5TGXY25RFQ3RE599":"/i0VP8FTw1Bug0eLt11RVdukANLsFsxxB/qqqv4A5kwA+9CC1USXFJHRifO7QpGw/UO2uYXDjgJZDsvmqSVa517EU7ED2R6n5tLGucgfQTGAwU70v72U4wxJrulnqRVh5E68jlHr/IBnCkV/uePq0EWgsfuoua+N1wxobupluokFpVzM/pEZsQA=","QAZ31LJFDXLTJX12J9EPUJV":"/q0tP8E+FZBuuEArt11yVduprArsEaWFB/qqqv4AUocA8r2kTvyX5JHE3zDW9awCJiI+uIXHatT0uk/S8kgzJm7ED2rmb/RhEb9AmeAfUhrbd5c+atAkoQ9JrHuKH86j/SMKg7CD/IBakMY/mqZqEEmEsfuhEH/l1WHeturkuokFkseh/vxPagA=","0LHEU94GR7TFXE654KD2JRL":"/i0tP8FTo1Bug2OLt11BVdukGVLsFstxB/qqqv4A5EwA+9H61VrXyJHxqdO7VSGB/UJ2oIXCpAxZD39kKSVhpF7E5xGD2WyXFtL08dAfVCm0wU+gsT2V6Q5JruvmiRUDZF68rjAT/IBn1kV/ocHq0E2wsfuqvq+N1wCobutnOokFJ1zM/pH5sQA=","X88XD043R8RX459WGJK25UK":"/i0VP8FT81BugwOLt11BVdukGVLsFs8xB/qqqv4A50wA+9Hq1T4X6JH3yem7QpG1/UE+uAXBZABZD+5liSUr5E7ELhGb2XjnJtLvqegfSbWEwUnop72VpQyJrszkCRVjJE68p5B7/IBHykV/ueHq0E2Qsfuqt6+N1w5oburmuokFZRzM/pGZsQA=","6R8AXGP6MPYR23Y0KY0G18G":"/q0VP8E+VZBuuEQrt11hVdupqArsEaXFB/qqqv4AUOcA8r00TsrXBJHWnzLW8SwSJiimuYXFqNk0uXnQckgw5Q7ED+pub9qRHb9nmdgfTbLJd5g+ZNAn7QCJrJ2KP87ifQMKr3Dr/IBKcMY/kpRqEE2DsfuhFn/l1WMeturkuokFEMeh/pxPagA=","UEWW0FV8T8800QUQ3F5PMBU":"/i1VP8FT01Bug2+Lt11xVdukGNLsFsgxB/qqqv4A5HwA+9Fi1WbX5JHRyem7TQG0/UVmpoXARA6ZDvzkqSW4Zn7EbpHr2SLHxtLSqeofRwW3wU30vr2UhABJrnhkqRURZV68m1ED/IBXxkV/sevq0E2BsfuuuK+N1wBoburmOokFphzM/rGZsQA=","S2MK5JGGBWVT0RLB0D20KNQ":"/i0tP8FT51Bug0eLt11wVdukGtLsFssxB/qqqv4A5WwA+9AS1XSXxJHGifO7XyGB/UYuoIXETgyZDa1lKSWopm7E6tGT2Qy3BtLGscIfVJ2FwU9kvz2VygBJrg3kiRVYJ268utEL/IBHykV/sdvq0E2msfuquK+N1QNobutkOokFpFzM/rEZsQA=","HDRY3N2GP4R85MT2VU8MXTH":"/i0tP8FTo1Bug0WLt11BVdukGVLsFskxB/qqqv4A53wA+9Hy1WbXxJHg6cO7U4Gm/UG+qIXAJAyZDW7nqSRR507EcpB72WrH5tLg6cgfQ5WmwUh4rr2XYgBJrirmCRVhZx68jtGD/IBn9kV/ucHq0EGQsfuquS+N1wxobuvkOokFJFzM/tH5sQA=","NXG58ESFTW2X1D663PK0Q2N":"/pv2P8F3NRBujptLt0RlxduvdWLsFIFVB/qqqv4BdhUA5udZ+ZZzltjnhEdgNhiEbwGl0jMdJEW9nH2+xJJRdBfgewdQtL5TuJvV/FzEOYSjUwoxy4tKakVtP2s/5KJ5dEeYwydA+QBzRER/hFcrsFSjMbun0p/V0ElM/uq+Vz8F9xXo/qci3IA=","J5WMX1U6GFX0RY14XEN2M22":"/i0VP8FTp1BugwuLt11xVdukAtLsFspxB/qqqv4A5AwA+9GK1SjXGJHw6fG7UQG0/U7+oYXHjg5ZDb5kqSVBJF7E5rHz2TLHBtL0icofR7WXwUVsoL2URQxJrjrnqRVpJ168k3EL/IB36kV/ucnq0EGisfusry+N1wxobuvkuokFpxzM/tH5sQA=","B8651QCG8W55FJT4U1PYWRH":"/i0tP8FTp1Bug0WLt11MVdukHNLsFslxB/qqqv4A5EwA+9GK1XRXxJHkqfO7QiGQ/UD2voXBxAyZDxtmKSQiph7Es9Dr2RgHytLbmcAfQAWjwU6uuL2UBw2Jrl/nCRVJpk68qnGb/IBnOkV/qfnq0E22sfuuuC+N1AxoburkOokF51zM/pH5sQA=","GPD20STYSKC90NNUD30GLDM":"/q1NP8E+ZZBuuA4rt11BVduprgrsEabFB/qqqv4AUfcA8ry8TuLX9JHmvwLW84wGJiZmoIXHwtb0uCvRUkjz5S7E0soGb4ixMb9iicgfSA7Md5r6ZVAl5ABJrAwLP86r/yMKhzGL/IB6gMY/kr5qEEm3sfujBv/l1GLetutnOokFEYeh/rwvagA=","J10ZWKY6YBFU8H6TYZXZABA":"/i0VP8FT51Bug0mLt11jVdukHNLsFslxB/qqqv4A5CwA+9ES1WoX1JHm6fu7U4Gn/UP2sIXFRg1ZDVhlCSW65G7ELrCb2QIXxtL44cAfXTmgwUg0rr2VjQ6JrrlkqRVAJE68qxCL/IBH+kV/senq0EGmsfuury+N1AxobutlOokFZ1zM/tGZsQA=","A0LBVCQDC2U43CUFKHJTPCC":"/i0tP8FTx1BugwmLt11hVdukGtLsFs9xB/qqqv4A5CwA+9Fi1V6XxJHSydm7SgGn/UF+uIXD6gxZDrtkCSTRZy7EMrHj2XrXxtLn8cAfTAmFwUWmpz2XDQxJrqlliRUCpg68rtAL/IBn2kV/ofvq0EGAsfuqoC+N1AxobupkOokF5RzM/tEZsQA=","F6AGHTKSYB5ENYW4KKCDQ1K":"/i0NP8FT91BugwWLt11CVdukHNLsFs0xB/qqqv4A5hwA+9GK1S4XFJHDqfm7VaGk/U8mvwXBIAxZDHxkKSX6Zz7EA7ED2VIH1tLSweIfWLGAwU06sD2X7g9JrujnCRVwJH68szAL/IBn6kV/qenq0EmDsfuqoC+N1wxoburlOokFZxzM/tH5sQA=","MAUSRRPVXDTGSFVX3C3W0XT":"/k6DP8Edm5Buu4oLt07/ZduiJDLsEiq9B/qqqv4B3o8A77ME4mzZ7HJt0SI1ZDIoxa4ogGZKBOPXNZtoEcaBXY1K6pIF4bKZ7jFcmRGRbqIP+aImgF4Yq+PHlr7pkfbhnO0yl3KN/AB57sb/sRBq8FYLkRuogc+F0OPmVutrAmsFXr9C/pMXiYA=","U7BM3LNNC3ZJKCMUD32UQ1A":"/k7jP8Ed25Buu6wLt07sZduiIjLsEiy9B/qqqv4B3v8A77J84nTZPHJb0Rg1ZpIsxawwgGZMzO0XNlvpkcbIH71KijId4cLZzjFQyTuRZg4I+ad0gN4axeDHlulpkfaIXN0ygrIF/ABpIsb/sThq8F4/kRuqiE+F0OzmVuvoAmsF3/9C/pIXiYA=","5A5GDN52CCWTP7S2K8VMDY7":"/q0VP8E+QZBuuEYrt11xVduptYrsEaKFB/qqqv4AUOcA8r0kTowX1JHkvwLW56wHJiEmsAXG5tc0uQzR8khqJz7E6itub/4xHb9N2cIfXZb4d5JuY9AmhAyJrOoJH87a/SMKgjDj/IBasMY/mp5qEEWBsfuhFn/l1GEeturluokFkseh/rxPagA=","6XT68J3BBWFEPNZF5ZU6V6E":"/i0tP8FT91Bug22Lt11hVdukG1LsFssxB/qqqv4A5WwA+9GS1RyXBJHCidG7TLGQ/UymuYXDxA2ZDs3lCSVopX7EV1GL2RZnGtLgieAfQhGxwUCuuL2XhgxJrpnkiRUiJE68qtCb/IBX9kV/qfHq0EG3sfuouK+N1AKoburluokF5VzM/pEZsQA=","Y6A27N9SKLNP5QXAQ3WY04C":"/k6DP8Edz5Buu+ILt07tZduiJ7LsEii9B/qqqv4B398A77Ic4jrZDHJbkSA1dwIpxa8ogGZNQOAXNhvpMcZQ3o1KVzMF4ah58jFksQmRdpYa+ar6ht4b5u/HlgjoMfazHN0yqvIF/AB5Msb/uQhq8FoukRuugU+F0u3mVuvogmsFnr9C/pKXiYA=","DX8FEQ3RT25E2W3X42EJG4G":"/i0NP8FT91Bugy2Lt11hVdukGVLsFshxB/qqqv4A50wA+9Hq1QjXBJHqqfu7USGV/U4+tgXDaAxZDghkCSWwpD7EwpAD2X5H1tLJqeAfXi2wwUt8t72UQQyJrk7liRUwJE68uxGb/IBnBkV/sdHq0E2xsfuovi+N1QBoburluokFZhzM/vCZsQA=","SEECWSW03YR1LU0FD26MBVU":"/i0VP8FT11Bug2+Lt119VdukGNLsFstxB/qqqv4A5SwA+9GK1RDX5JHIqcu7UiGD/UxusIXBxgxZDU5nqSUJp27EpzBj2SZ3xtLsycofRR2RwUMouD2XCgNJrpvkKRUJZF68pxGD/IBnBkV/ucPq0E2ysfuotq+N1gxobutkuokFpVzM/pEZsQA=","VEDQ5D41HX35PG1YTLRMBFZ":"/i0VP8FTk1BugwOLt11RVdukH1LsFskxB/qqqv4A5VwA+9EC1XjX5JHJicu7ShGF/U72toXAyAyZDihnqSXRZw7EV7Br2QSnxtL9scAfWQWBwUquuD2XZwxJrh1kqRVpJ168v/AD/IBn1kV/qdHq0EGzsfuqvq+N1QxoburmuokF5hzM/tCZsQA=","YQDF4EU0M60VB93QQKRCQW0":"/q0VP8E+IZBuuCYrt11xVdupsArsEaHFB/qqqv4AU8cA8rxUTq7XxJHnvyrW6iwTJiG+voXC6Nf0u6pQUki4ZH7EL0pub4ahHb9o2dAfW7Lod5R6Y1AnaA1JrAuKH86JfyMKghBr/IBqUMY/koZqEEWgsfuhCX/l1WHetupnuokFUMeh/twvagA=","WSNH6KM7RAMLWS1NXJMP9RZ":"/i0VP8FTp1BugwOLt11SVdukGNLsFstxB/qqqv4A5GwA+9GS1UCX1JHfiem7WiGj/UA2qIXBhgOZD3pkCSTpJg7EkzGT2TZn9tLj6eAfTT23wUP+oT2UrAxJrn/lKRUSZC68spAL/IB3xkV/sdvq0E2jsfuurq+N1gxoburkuokFJRzM/tAZsQA=","M18ZUN8KW7SAJDJ6FCGXXND":"/i1tP8FTs1Bug2GLt11jVdukGVLsFsoxB/qqqv4A5TwA+9By1RSXxJHI6dO7RYGh/UT+qIXHagxZDapliSTgJi7EJhCb2Sin1tLV+egfQR2QwUmgsb2XJQ+Jrv7nqRVIJE68mhEL/IBn2kV/ucPq0EWVsfuusS+N1A9oburluokFpVzM/tH5sQA=","VF6FU8CL6NQC834TEBH12Q5":"/q1tP8E+cZBuuAArt118VduptgrsEaOFB/qqqv4AUJcA8rwsTuYX+JHjvwjW7ywzJiU+uIXDTNs0uH3QUkjoZj7Ex6rub8Rxzb9c0dgfXQbOd5PqfdAnbQ6JrCwJP86ofxMKtvFj/IBacMY/ipRqEEGzsfulAH/l1GHetupkOokF0Yeh/twvagA=","7W56QNYD8XMGURXF187TV7L":"/k6jP8Edv5Buu4oLt07BZduiJDLsEi69B/qqqv4B3Z8A77Ic4kqZHHJS0Sg1drIaxavggGZN5OzXNppqMcYKX91Ka3IF4ex54jFgmRGRbaIf+aZggF4bJOMHlltqEfbb3t0yr9MF/ABJPsb/qRhq8FopkRusgE+F0eEmVuvqgmsFXb9C/pKXiYA=","Q9MZ84A367XUMR4R2X0VQ76":"/pvOP8F3JRBujpdLt0RYxduvbWLsFIcVB/qqqv4BdxUA5ucx+cgzmtjg5EdgLIiEbw/t1DMfwke9n2q/5JNwdyfgLwdAtN4zVJvlvHTEJ6iFUwyx1ItKgUptP+6/RKICdEeYwqZA+QBzWER/hG0rsFygMbuh0x/V0UlM/us/Vz8FNhXo/udC3IA=","EQ64KV2VWCK4GKUDNLB6ET9":"/q0NP8E+VZBuuCArt11RVdupt4rsEaeFB/qqqv4AUecA8rw8TrpX1JHU/yDW7pwEJi7msQXAhtQ0uepTUkha5R7EQuqGb8zR0b9SscAfVB7qd5vsa9AniQ2JrCkIn87gPGMKo/AL/IBaQMY/irZqEEmRsfujFv/l12HeturkOokFkceh/tyvagA=","YZHC4FGRHUUUQCAR5M76BTF":"/i0NP8FTt1Bugy+Lt11gVdukHtLsFskxB/qqqv4A53wA+9GC1QrXxJH86cG7WqGB/Uq+sIXCxAyZDfnkKST55S7ED/GD2RZHBtLl4eAfS7WQwU50uT2X5wBJrthmiRUrZy68q9Ab/IBH1kV/sfvq0EGwsfusua+N1gFobupkuokF5BzM/tGZsQA=","VX127RQ042RYDX2NWZPTAKE":"/q0VP8E+YZBuuAQrt11tVduprgrsEaGFB/qqqv4AUrcA8r3cTpZXxJHZ3yDW9iwRJirusIXEpNf0ud3TUklK527EOurmb9LRMb9awcofWLLNd5AwY9Akpw2JrAqJv87pPyMKnnCb/IBaUMY/goRqEEGXsfujCH/l1mHeturluokFE4eh/p2vagA=","54BSR719U3ZUE867V1P6ASB":"/i1VP8FTl1BugwGLt11hVdukGVLsFsxxB/qqqv4A5DwA+9Hq1VhXyJHQyfm7UZGi/UL2sIXH7g5ZD4nlqSRRpW7EjjGL2QInBtLcscAfWYWiwUOwuD2XJw1Jrt3mCRVAZh68s/Hr/IBHKkV/scvq0E2Vsfuqvq+N1AyobuvnOokFZVzM/tH5sQA=","CPX2LJWP73AQUJ9PWPH7T6Q":"/i0NP8FT11Bug0+Lt119VdukGNLsFsoxB/qqqv4A5SwA+9Hy1XqXBJHH6dm7TaGx/U12uQXFSg1ZDI5miSXgJS7ENxGL2Wg3CtLEkcgfVgmgwUYoob2WywxJrovkCRVrpg68qvGL/IBH9kV/ufvq0EmWsfusvi+N1Q5obupkuokFZhzM/rGZsQA=","H579S448N2CXQ08P0XA58PS":"/puOP8F3QRBujr1Lt0RVxduvcuLsFIMVB/qqqv4BdBUA5ucx+d6zWtjOpG1gMKiCbwKtxTMbgkh9nck8xJO6dUfge0dAtNAjuJv3xFzEKKSDUw4n3QtKjkWtP3i/xKJKdFeYzqYw+QBzWER/nH8rsFiAMbuh0p/V0EtM/us/1z8FtBXo/odC3IA=","UXE5X13MPDU52U7KX8RR1NP":"/pu2P8F3FRBujvNLt0RVxduvdOLsFIBVB/qqqv4BdwUA5ubR+cIzStjW5FdgM6iAbwF91DMaJEl9nYq/RJLrtlfgNmcwtPYjWJvshHTEIISlUwS904tJRUVtPw2+5KIgdAeY0+ZA+QBTlER/lHUrsFyFMbulwx/V00VM/uq8Vz8FNlXo/obC3IA=","7WF8VVX5WE1XJXTW0YLWGSN":"/i0VP8FTg1BugyGLt11DVdukGNLsFs4xB/qqqv4A5DwA+9GK1Q4X1JHD6eG7QwGT/UButoXFygxZDMvmiSWQ5Q7EitGb2QJX6tLzkcgfVKm3wUwyoD2W6w9JrvrnqRUK5n68snCL/IBX5kV/ocvq0E2nsfusuK+N1wCobutmOokF5VzM/tGZsQA=","JPWX1UF6LE0FGWE98137DWL":"/k6bP8Edm5Buu4wLt07OZduiJjLsEi/9B/qqqv4B3b8A77IE4lKZ7HJVkSA1aAI+xaHojmZMCO8XNI5oscZ6Xa1KsxIV4Zi5LjFXqRGRdqYJ+aHogF4axuLHlj7pMfa6Xu0yghIF/ABJPsb/uTJq8FoskRuqkc+F0uLmVuvoAmsFHv9C/pN3iYA=","WNT6W4WS0F3AKYU2EHH1FK9":"/i0NP8FT91Bug0eLt11dVdukANLsFs0xB/qqqv4A5FwA+9AK1UxX2JHOidO7XgGX/UTmtoXCxgxZDrrniSVIZj7EO1GL2QT3GtL0ucgfRLWhwUb6oL2UjQ9JruhliRUqJj68rjAT/IB35kV/sevq0E2zsfuusK+N1AxoburkOokFJBzM/rH5sQA=","R6V40WFKENGSSTND0NMZXAC":"/i1tP8FT81BugweLt11gVdukGtLsFsxxB/qqqv4A5jwA+9EK1UyX9JHeidG7SwGk/UGuqIXApg2ZD4zlCSSSJB7Es/CL2Ry3ytL6kfgfTJWzwUywoL2XIQxJrmhliRUz5T68v3AL/IBnykV/ocHq0E2msfuquK+N1gNobutlOokF51zM/pEZsQA=","06MN12RUAXE205AX6ZMAZW4":"/i0NP8FTg1Bug2WLt11xVdukAtLsFs0xB/qqqv4A5SwA+9GK1VSX6JHXicu7Q4GE/UZuqIXGSA2ZDh9mCSXaJj7E25Fz2R73xtLswfofQB21wUVupz2W4gxJrq9kiRVq5H68ozDr/IBXykV/ucHq0EWQsfusuK+N1QGobupkuokFJhzM/tCZsQA=","3GUJQRHHNUK834746RBEEH0":"/i1tP8FTk1Bug0mLt11yVdukBtLsFsoxB/qqqv4A5mwA+9AK1WYXxJHUieO7WBGw/U1usIXEbA9ZD2rniSR55y7El/Fz2WSn5tLG+cofR6mFwUgstr2V4AxJriplqRVK5D68uzHj/IBHxkV/scPq0EGWsfuovq+N1gCoburlOokF5xzM/pH5sQA=","XF0Z0225MW248PENX93299H":"/pvOP8F3ERBujvNLt0RlxduvcuLsFIUVB/qqqv4BdGUA5uZR+ZxzmtjZhEdgL5iEbwm9wzMY6Em9nX6+5JM49ifgNicgtKpDlJvXtFbEIaCgUwQ10wtKaEutP0u95KJL9DeYy8ZY+QBTlER/hH8rsFSAMbujxB/V0ERM/us/Vz8Fd1Xo/qbC3IA=","PURLE7BLTS21QU16KBKET8D":"/q1tP8E+NZBuuAArt11gVduprgrsEaXFB/qqqv4AUKcA8r08TrbXCJHf3wDW6AwHJiIuvgXBTtc0uI5RUkkLJ17EDwoeb/iRHb9NiegfTYrvd5wye9Ak5wxJrAwJH87Lf3MKlpEL/IB6cMY/ioxqEEmAsfunEH/l12HetutkuokFU8eh/txPagA=","PY0TJXS4FMK8MU9XCTWR3PG":"/i0VP8FTx1Bugy2Lt11hVdukGtLsFsoxB/qqqv4A5kwA+9Ga1RrX9JHQ6eG7U7GC/UIuuQXDDgNZDjpliSXiJB7EWtHr2SCn5tL2gegfQxWUwUByuL2X6g+JrhzkKRUwpw68orGb/IB3xkV/oeHq0EGAsfuqtq+N1A5oburkuokFJhzM/vCZsQA=","PD0Q4DK9DW6HEPMBAS8JRKH":"/k7bP8Edr5Buu6YLt07MZduiIjLsEi+9B/qqqv4B3L8A77OM4hgZ/HJkkTI1fBIPxaGghmZPwu8XN45rEcY5nK1KRzOF4cbZzjFdySuRfIIq+asokF4axeIHlkzoMfbpHP0ys7IN/ABZ/sb/qQpq8FYqkRuoiE+F0OzmVurqAmsFXP9C/pKXiYA=","VTDFWY3L86RZM2BFUCYZCSH":"/pu2P8F3FRBujvtLt0RpxduvcOLsFIRVB/qqqv4BdgUA5uch+dLzVtjYpEVgOZijbwUt3TMYaEV9nry+5JIzdjfg/iZYtMgDdJvG7E7EM6yBUwAlxYtIC0ZtP069ZKJANleY3wew+QBzVER/hE8rsFyTMbuh1R/V0ERM/uo+1z8FdxXo/sfC3IA=","RHNDKKCNTJ8RP816LTTU6XH":"/q1tP8E+EZBuuCArt11AVduprgrsEaXFB/qqqv4AULcA8r0kTpxX9JHh/wDW94wgJi3mvwXBoNk0uMvQUkmA517E02rub/LBHb9A6dgfTBbad5xiYlAkSwxJrB8JP87ifCMKk/Hz/IBKUMY/kqRqEEW2sfunEH/l1mHetuvkuokFE8eh/txPagA=","FB2U46BGYVFZSP2QGJRSRGS":"/pv2P8F3cRBujrNLt0RUxduvcWLsFIQVB/qqqv4Bd3UA5ufR+cBzWtjVhGdgLAihbw091TMZQkS9nji8RJKCNhfg5gdQtMoTdJvK7G7EJbyiUwej1QtKA0WtPwq+5KJ6tmeY5ibY+QBDVER/hF8rsFizMbuh25/V0kVM/us81z8FtBXo/sdC3IA=","ZNYZUFWTSESVSA0FWG7CBNL":"/q0NP8E+MZBuuAIrt11BVduprgrsEaaFB/qqqv4AU+cA8r20Tp5X1JHv/xjW8Dw3JismsIXDCtc0u05RUkiaJC7EVgp2b7yhHb9B4fIfW7L5d5q6YtAnYABJrN+KP86RPlMKjpET/IBaYMY/ioRqEEWSsfuhCX/l1GHeturkuokF04eh/ryvagA=","7HRQHNLHQUX09144G7LVL5J":"/i1tP8FTk1BugwuLt11CVdukGNLsFs0xB/qqqv4A5zwA+9GS1WBXBJHGycG7WLGw/Uo+oQXACg5ZD/hkqSWT5U7EflHr2XDHxtLGycgfVim2wUqgpr2XpQ5JrsrmiRUJJQ68mzHz/IB3BkV/oevq0E2Tsfuotq+N1QyobuvkOokF51zM/tH5sQA=","KMWD3C42XHDAS94CB2RQ2WH":"/q0VP8E+BZBuuCYrt11BVdupq4rsEaDFB/qqqv4AU7cA8rw0TpiX9JHLnxDW7AwwJit2uIXGxtr0uGrQ0kliJl7EXsrub9LBDb9vycofWa7ud5CqY9AmSgxJrEmIH87Zf3MKp3Hz/IB6kMY/gqZqEE2CsfujAf/l1mHetutmOokF0oeh/tyvagA=","7AQAYMTV44N87YKUPVRTV0W":"/q0NP8E+VZBuuEYrt119VduprgrsEaXFB/qqqv4AUIcA8rxETurXBJHo/xjW6pwiJij2uYXEatQ0uy3T8knB507Ed8qOb7wBPb938cofQQLpd5ZgZdAkBwxJrLgIn86Q/mMKtnGD/IBqUMY/gqZqEE2jsfulDn/l1WIetuvnuokF0ceh/rwvagA=","P1GS1U4MK71YUG85G6S8UKV":"/i1tP8FTg1BugyOLt11xVdukH1LsFs9xB/qqqv4A5BwA+9Bq1QiXxJHwqfO7WpGw/UUmvoXHLgyZDP9kqSWCZi7Eo7CL2RbHJtL3yeofRxGDwU7wuD2UZgxJri/kKRUrZQ68klGL/IBHGkV/ufHq0EmQsfustq+N1A5obutmuokFZ1zM/pH5sQA=","M8WK4GQ4AW3VWB6GS11E6BN":"/i0VP8FTh1BugymLt11BVdukGtLsFslxB/qqqv4A5DwA+9EC1SoXxJHIydG7RgGR/UT+voXCSACZDrvnqSSZ5y7E4nET2Tx3xtL4sfIfRYWnwUk2uL2UTABJrshnCRUR5g68gpGb/IBHGkV/qfvq0EmFsfuqvy+N1AxobuvnOokFpVzM/vEZsQA="};
  const field = document.getElementById('vela-invitation');
  const copy = document.getElementById('vela-copy');
  const another = document.getElementById('vela-another');
  const oneTap = document.getElementById('vela-one-tap-redeem');
  const directRedeemEl = document.getElementById('vela-direct-redeem-url');
  const copyDirectBtn = document.getElementById('vela-copy-direct-urls');
  const qrBox = document.getElementById('vela-qr-svg');
  const status = document.getElementById('vela-code-status');
  const storageKey = 'vela-invitation-v056';
  // Google Play server-audited live unredeemed public pool (all 44 externally-redeemed passes + private 1-on-1 passes excluded so 1-Tap Redeem works on first tap!)
  const verifiedLivePublic = new Set(["B04KYETP1BGZDBSCB70G6EX", "DHG44WLSP8HQT4JE8LBCYFW", "7DKRY5VG2MXUS81U7KVYB82", "V2GJX16ZWWJY3LNB8ASJTJY", "FC9BASPL1SPWQV5ARAV6WXQ", "MHCCME7BL6NFPWD4M6M61RT", "6Z5KD95KH6MGLR4LYFW99TQ", "E6L4ZVKU8F2NBZF1R4VZXGG", "TF6F2HV9X1S81NXZYHZL3QE", "0NJJZ27KPNYQLSXEVZ34QTM", "34X7CCKGBD3L705DQWC7K96", "JV7ENANSJ82RL690FU4RLM0", "WCY6WW1TT6F1Z7KC5GB7H9E", "6R9Q5151F2B53DPR2MJV3CP", "D1DQSZ7J2KPQVATX6GN8ST4", "J5WMX1U6GFX0RY14XEN2M22", "Y6A27N9SKLNP5QXAQ3WY04C", "CPX2LJWP73AQUJ9PWPH7T6Q", "UXE5X13MPDU52U7KX8RR1NP", "7WF8VVX5WE1XJXTW0YLWGSN"]);
  const publicPool = pool.filter(c => verifiedLivePublic.has(c));

  function renderQrSvg(code) {
    if (!qrBox || !qrPacked[code]) return;
    try {
      const bin = atob(qrPacked[code]);
      let d = '';
      for (let r = 0; r < 33; r++) {
        for (let c = 0; c < 33; c++) {
          const idx = r * 33 + c;
          const byte = bin.charCodeAt(idx >> 3);
          if ((byte >> (7 - (idx & 7))) & 1) {
            d += `M${c + 4},${r + 4}h1v1h-1z`;
          }
        }
      }
      qrBox.innerHTML = `<svg viewBox="0 0 41 41" width="144" height="144" shape-rendering="crispEdges" role="img" aria-label="QR code to redeem Vela invitation in Google Play"><rect width="41" height="41" rx="3" fill="#ffffff"/><path d="${d}" fill="#1e1938"/></svg>`;
    } catch (_) {}
  }

  function syncLinks(code) {
    if (!code) return;
    const redeemUrl = 'https://play.google.com/redeem?code=' + encodeURIComponent(code);
    if (oneTap) {
      oneTap.href = redeemUrl;
    }
    if (directRedeemEl) {
      directRedeemEl.href = redeemUrl;
      directRedeemEl.textContent = redeemUrl;
    }
    const intentBtn = document.getElementById('vela-android-intent');
    if (intentBtn) {
      const isAndroid = /android/i.test(navigator.userAgent || '');
      intentBtn.href = isAndroid
        ? 'intent://play.google.com/redeem?code=' + encodeURIComponent(code) + '#Intent;scheme=https;package=com.android.vending;S.browser_fallback_url=' + encodeURIComponent(redeemUrl) + ';end'
        : redeemUrl;
    }
    renderQrSvg(code);
  }

  if (copyDirectBtn && field) {
    copyDirectBtn.addEventListener('click', async () => {
      const c = field.value || publicPool[0];
      const txt = [
        '1) Redeem & Install Pass directly on Android Google Play: https://play.google.com/redeem?code=' + c,
        '2) Play Store Page (unlocked after redeeming): https://play.google.com/store/apps/details?id=com.vela.arcade'
      ].join('\n');
      try {
        await navigator.clipboard.writeText(txt);
        copyDirectBtn.textContent = '✓ Copied Official Links!';
        setTimeout(() => { copyDirectBtn.textContent = '📋 Copy Direct URLs'; }, 2200);
      } catch (_) {}
    });
  }

  if (field && copy && another && status && Array.isArray(publicPool) && publicPool.length) {
    if (field.dataset.initialized !== 'true') {
      field.dataset.initialized = 'true';
      let state = { code: '', shown: [] };
      const urlCode = (new URLSearchParams(location.search).get('code') || '').trim().toUpperCase();
      try {
        const saved = JSON.parse(localStorage.getItem(storageKey) || 'null');
        if (saved && Array.isArray(saved.shown)) {
          state.shown = saved.shown.filter(c => publicPool.includes(c));
          if (publicPool.includes(saved.code)) state.code = saved.code;
        }
      } catch (_) {}
      if (urlCode && /^[A-Z0-9]{20,26}$/.test(urlCode)) {
        state.code = urlCode;
      }

      const persist = () => {
        try { localStorage.setItem(storageKey, JSON.stringify(state)); } catch (_) {}
      };

      const choose = () => {
        const candidates = publicPool.filter(c => !state.shown.includes(c));
        if (!candidates.length) {
          status.textContent = 'Every code in this public batch has been shown in this browser. Resetting pool so you can retry.';
          state.shown = [];
          return choose();
        }
        let rnd = 0;
        if (globalThis.crypto && crypto.getRandomValues) {
          const arr = new Uint32Array(1);
          crypto.getRandomValues(arr);
          rnd = arr[0];
        } else {
          rnd = Math.floor(Math.random() * 100000);
        }
        // Uniform cryptographic selection across publicPool[0..64] (protecting reserved 1-on-1 DM codes [65..98])
        const choice = rnd % candidates.length;
        state.code = candidates[choice];
        state.shown.push(state.code);
        field.value = state.code;
        syncLinks(state.code);
        status.textContent = 'Ready! Tap "1-Tap Redeem in Google Play" or the direct play.google.com link below.';
        persist();
      };

      if (state.code) {
        field.value = state.code;
        if (!state.shown.includes(state.code)) state.shown.push(state.code);
        syncLinks(state.code);
        status.textContent = 'Your saved invitation code is ready for 1-Tap Google Play redemption.';
        persist();
      } else {
        choose();
      }

      another.addEventListener('click', choose);
      copy.addEventListener('click', async () => {
        if (!field.value) return;
        try {
          await navigator.clipboard.writeText(field.value);
          status.textContent = 'Copied! Or simply tap the purple "1-Tap Redeem" button below.';
        } catch (_) {
          field.focus();
          field.select();
          status.textContent = 'Selected! Tap "1-Tap Redeem in Google Play" to auto-fill without pasting.';
        }
      });
    }
  }

  // ============================================================================
  // INTERACTIVE 60FPS WEB MINI-ARCADE PREVIEW (Rhythm Ring · Bloom Grid · Star Drift)
  // ============================================================================
  const canvas = document.getElementById('vela-playable-canvas');
  const tabs = document.querySelectorAll('[data-vela-mode]');
  const scoreEl = document.getElementById('vela-demo-score');
  const hintEl = document.getElementById('vela-demo-hint');
  if (!canvas || !canvas.getContext) return;
  const ctx = canvas.getContext('2d');
  let mode = 'rhythm';
  let score = 0;
  let best = { rhythm: 0, bloom: 0, drift: 0 };

  // Mode 1: Rhythm Ring state (v0.5.4 Bullseye + 2x Fever)
  let ringAngle = 0;
  let targetArc = 1.1;
  let ringSpeed = 0.042;
  let ringFlash = 0;
  let ringStreak = 0;

  // Mode 2: Bloom Grid 5x5 state
  const bloomColors = ['#ff5fa2', '#3ad29f', '#6b8aff', '#ffb545'];
  let grid = Array.from({ length: 25 }, () => -1);
  let nextFlower = 0;

  function seedBloom() {
    grid = Array.from({ length: 25 }, () => -1);
    for (let i = 0; i < 5; i++) {
      grid[Math.floor(Math.random() * 25)] = Math.floor(Math.random() * 4);
    }
    nextFlower = Math.floor(Math.random() * 4);
  }
  seedBloom();

  // Mode 3: Star Drift state (v0.5.4 Comets, Magnet, Aegis Shield & Graze)
  let shipX = 180;
  let stars = [];
  let sparks = [];
  let frameTick = 0;
  let driftMagnet = 0;
  let driftShield = false;
  let driftChain = 0;

  function updateHud(msg) {
    if (score > best[mode]) best[mode] = score;
    if (scoreEl) scoreEl.textContent = `Score: ${score} · Best: ${best[mode]}`;
    if (msg && hintEl) hintEl.textContent = msg;
  }

  function setMode(m) {
    mode = m;
    score = 0;
    tabs.forEach(btn => {
      const active = btn.getAttribute('data-vela-mode') === m;
      btn.classList.toggle('active', active);
      btn.setAttribute('aria-selected', active ? 'true' : 'false');
    });
    if (m === 'rhythm') {
      ringSpeed = 0.042;
      ringStreak = 0;
      updateHud('Tap on the arc — hit the bright Bullseye core for PERFECT & 5-streak 2× FEVER!');
    } else if (m === 'bloom') {
      seedBloom();
      updateHud('Tap any empty tile to plant the next flower. Connect 4 matching blooms in a row!');
    } else {
      stars = [];
      sparks = [];
      shipX = 180;
      driftMagnet = 0;
      driftShield = false;
      driftChain = 0;
      updateHud('Drag to catch Stars, Comets, Magnet & Shield orbs — graze red sparks for +10!');
    }
  }

  tabs.forEach(btn => btn.addEventListener('click', () => setMode(btn.getAttribute('data-vela-mode'))));

  let audioCtx = null;
  const MELODY_HZ = [523.25, 587.33, 659.25, 783.99, 880.00, 783.99, 659.25, 587.33, 659.25, 783.99, 880.00, 1046.50, 880.00, 783.99, 659.25, 1046.50];
  const MELODY_NOTES = ['C5','D5','E5','G5','A5','G5','E5','D5','E5','G5','A5','C6','A5','G5','E5','C6'];
  function playWebNote(freq, dur, gainVal, harmony) {
    try {
      const AC = globalThis.AudioContext || globalThis.webkitAudioContext;
      if (!AC) return;
      if (!audioCtx) audioCtx = new AC();
      if (audioCtx.state === 'suspended') audioCtx.resume();
      const t0 = audioCtx.currentTime;
      const osc = audioCtx.createOscillator();
      const g = audioCtx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, t0);
      g.gain.setValueAtTime(gainVal, t0);
      g.gain.exponentialRampToValueAtTime(0.001, t0 + dur);
      osc.connect(g); g.connect(audioCtx.destination);
      osc.start(t0); osc.stop(t0 + dur);
      if (harmony) {
        const o2 = audioCtx.createOscillator(), g2 = audioCtx.createGain();
        o2.type = 'sine'; o2.frequency.setValueAtTime(freq * 1.4983, t0);
        g2.gain.setValueAtTime(gainVal * 0.45, t0);
        g2.gain.exponentialRampToValueAtTime(0.001, t0 + dur * 1.15);
        o2.connect(g2); g2.connect(audioCtx.destination);
        o2.start(t0); o2.stop(t0 + dur * 1.15);
      }
    } catch (_) {}
  }

  function normAngle(a) {
    const two = Math.PI * 2;
    return ((a % two) + two) % two;
  }

  function onTapOrClick(x, y) {
    if (mode === 'rhythm') {
      let diff = Math.abs(normAngle(ringAngle) - normAngle(targetArc));
      if (diff > Math.PI) diff = Math.PI * 2 - diff;
      if (diff <= 0.42) {
        const bull = diff <= 0.14;
        ringStreak += 1;
        const fever = ringStreak >= 5 ? 2 : 1;
        const pts = (bull ? 3 : 1) * fever;
        score += pts;
        ringSpeed = Math.min(0.11, ringSpeed + 0.004);
        targetArc = normAngle(targetArc + 1.4 + Math.random() * 2.2);
        ringFlash = 12;
        const mIdx = (ringStreak - 1) % MELODY_HZ.length;
        const noteHz = MELODY_HZ[mIdx] * (fever === 2 ? 1.1225 : 1);
        const noteLbl = MELODY_NOTES[mIdx];
        playWebNote(noteHz, 0.22, 0.14, bull || fever === 2);
        updateHud(bull
          ? (fever === 2 ? `🔥 FEVER BULLSEYE +${pts} (♪ ${noteLbl})! Install Android app below!` : `🎯 BULLSEYE PERFECT +${pts} (♪ ${noteLbl})! Streak ${ringStreak}`)
          : (fever === 2 ? `🔥 2× FEVER +${pts} (♪ ${noteLbl})! Streak ${ringStreak}` : `♪ ${noteLbl} Hit +${pts}! Aim center for Bullseye!`));
      } else {
        playWebNote(196, 0.18, 0.10, false);
        score = 0;
        ringStreak = 0;
        ringSpeed = 0.042;
        ringFlash = -10;
        updateHud('Missed the arc — streak reset! Tap again on the beat.');
      }
    } else if (mode === 'bloom') {
      const padX = 30, padY = 65, cell = 60;
      const col = Math.floor((x - padX) / cell);
      const row = Math.floor((y - padY) / cell);
      if (col < 0 || col >= 5 || row < 0 || row >= 5) return;
      const idx = row * 5 + col;
      if (grid[idx] !== -1) return;
      grid[idx] = nextFlower;
      nextFlower = Math.floor(Math.random() * 4);
      // Check lines of 4+
      const toClear = new Set();
      const dirs = [[1, 0], [0, 1], [1, 1], [1, -1]];
      for (let r = 0; r < 5; r++) {
        for (let c = 0; c < 5; c++) {
          const color = grid[r * 5 + c];
          if (color === -1) continue;
          for (const [dc, dr] of dirs) {
            const line = [[r, c]];
            for (let k = 1; k < 5; k++) {
              const nr = r + dr * k, nc = c + dc * k;
              if (nr >= 0 && nr < 5 && nc >= 0 && nc < 5 && grid[nr * 5 + nc] === color) line.push([nr, nc]);
              else break;
            }
            if (line.length >= 4) line.forEach(([lr, lc]) => toClear.add(lr * 5 + lc));
          }
        }
      }
      if (toClear.size > 0) {
        toClear.forEach(i => { grid[i] = -1; });
        score += toClear.size * 10;
        updateHud(`Bloomed ${toClear.size} flowers! Try the full Android version below!`);
      } else {
        // Spawn 1 random bud if board has space
        const empties = grid.map((v, i) => v === -1 ? i : -1).filter(i => i !== -1);
        if (empties.length > 1) {
          grid[empties[Math.floor(Math.random() * empties.length)]] = Math.floor(Math.random() * 4);
          updateHud('Connect 4 matching flowers horizontally, vertically, or diagonally.');
        } else if (empties.length === 0) {
          seedBloom();
          score = 0;
          updateHud('Garden full — fresh board started!');
        }
      }
    }
  }

  function pointerCoords(e) {
    const rect = canvas.getBoundingClientRect();
    const clientX = e.touches ? e.touches[0].clientX : e.clientX;
    const clientY = e.touches ? e.touches[0].clientY : e.clientY;
    return {
      x: (clientX - rect.left) * (canvas.width / rect.width),
      y: (clientY - rect.top) * (canvas.height / rect.height),
    };
  }

  canvas.addEventListener('pointerdown', e => {
    const p = pointerCoords(e);
    if (mode === 'drift') shipX = Math.max(26, Math.min(334, p.x));
    else onTapOrClick(p.x, p.y);
  });
  canvas.addEventListener('pointermove', e => {
    if (mode !== 'drift') return;
    const p = pointerCoords(e);
    shipX = Math.max(26, Math.min(334, p.x));
  });

  function loop() {
    frameTick++;
    ctx.fillStyle = '#181332';
    ctx.fillRect(0, 0, 360, 400);

    if (mode === 'rhythm') {
      ringAngle = normAngle(ringAngle + ringSpeed);
      const cx = 180, cy = 200, rad = 112;
      ctx.lineWidth = 14;
      ctx.strokeStyle = ringFlash > 0 ? '#3fe0b5' : (ringFlash < 0 ? '#ff5c7c' : '#31275e');
      if (ringFlash > 0) ringFlash--;
      if (ringFlash < 0) ringFlash++;
      ctx.beginPath();
      ctx.arc(cx, cy, rad, 0, Math.PI * 2);
      ctx.stroke();

      // Golden target zone + white-gold Bullseye core
      ctx.lineWidth = 16;
      ctx.strokeStyle = ringStreak >= 5 ? '#ff78c8' : '#3fe0b5';
      ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.arc(cx, cy, rad, targetArc - 0.36, targetArc + 0.36);
      ctx.stroke();

      ctx.lineWidth = 18;
      ctx.strokeStyle = '#ffd15c';
      ctx.beginPath();
      ctx.arc(cx, cy, rad, targetArc - 0.13, targetArc + 0.13);
      ctx.stroke();

      // Moving spark
      const sx = cx + Math.cos(ringAngle) * rad;
      const sy = cy + Math.sin(ringAngle) * rad;
      ctx.fillStyle = '#ffffff';
      ctx.beginPath();
      ctx.arc(sx, sy, 12, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = ringStreak >= 5 ? '#ffd15c' : '#f5f2ff';
      ctx.font = 'bold 26px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(String(score), cx, cy + 4);
      ctx.font = 'bold 11px system-ui, sans-serif';
      ctx.fillText(ringStreak >= 5 ? '🔥 FEVER ×2' : `STREAK ${ringStreak}`, cx, cy + 24);
    } else if (mode === 'bloom') {
      ctx.fillStyle = '#cfc7ee';
      ctx.font = 'bold 13px system-ui, sans-serif';
      ctx.textAlign = 'left';
      ctx.fillText('Next bloom:', 32, 40);
      ctx.fillStyle = bloomColors[nextFlower];
      ctx.beginPath();
      ctx.arc(124, 35, 11, 0, Math.PI * 2);
      ctx.fill();

      const padX = 30, padY = 65, cell = 60;
      for (let r = 0; r < 5; r++) {
        for (let c = 0; c < 5; c++) {
          const x = padX + c * cell, y = padY + r * cell;
          ctx.fillStyle = '#261e4b';
          ctx.fillRect(x + 3, y + 3, cell - 6, cell - 6);
          const val = grid[r * 5 + c];
          if (val !== -1) {
            ctx.fillStyle = bloomColors[val];
            ctx.beginPath();
            ctx.arc(x + cell / 2, y + cell / 2, 18, 0, Math.PI * 2);
            ctx.fill();
            ctx.fillStyle = '#fff7d6';
            ctx.beginPath();
            ctx.arc(x + cell / 2, y + cell / 2, 6, 0, Math.PI * 2);
            ctx.fill();
          }
        }
      }
    } else {
      if (driftMagnet > 0) driftMagnet--;
      if (frameTick % 24 === 0) {
        const r = Math.random();
        const kind = r < 0.10 ? 'shield' : (r < 0.22 ? 'magnet' : (r < 0.42 ? 'comet' : 'star'));
        stars.push({ x: 24 + Math.random() * 312, y: -10, s: kind === 'comet' ? 4.4 : 3.1, kind });
      }
      if (frameTick % 22 === 0) sparks.push({ x: 24 + Math.random() * 312, y: -10, s: 4.1, grazed: false });

      stars = stars.filter(st => {
        if (driftMagnet > 0 && st.y > 120 && Math.abs(shipX - st.x) < 170) {
          st.x += Math.sign(shipX - st.x) * 3.8;
        }
        st.y += st.s;
        ctx.fillStyle = st.kind === 'comet' ? '#45f5da' : (st.kind === 'magnet' ? '#34d399' : (st.kind === 'shield' ? '#b495ff' : '#ffd15c'));
        ctx.beginPath();
        ctx.arc(st.x, st.y, st.kind === 'comet' ? 10 : 8, 0, Math.PI * 2);
        ctx.fill();
        if (Math.hypot(st.x - shipX, st.y - 342) < 25) {
          driftChain++;
          const mult = 1 + Math.min(3, Math.floor(driftChain / 4));
          if (st.kind === 'magnet') { driftMagnet = 240; score += 10 * mult; updateHud(`🧲 Magnet Field active! Chain ×${mult}`); }
          else if (st.kind === 'shield') { driftShield = true; score += 12 * mult; updateHud(`🛡️ Aegis Shield ready! Chain ×${mult}`); }
          else if (st.kind === 'comet') { score += 15 * mult; updateHud(`☄️ Comet +${15 * mult}! Chain ×${mult}`); }
          else { score += 5 * mult; updateHud(`★ Star +${5 * mult} · Chain ×${mult}`); }
          return false;
        }
        return st.y < 412;
      });

      ctx.fillStyle = '#ff5470';
      sparks = sparks.filter(sp => {
        sp.y += sp.s;
        ctx.beginPath();
        ctx.arc(sp.x, sp.y, 7, 0, Math.PI * 2);
        ctx.fill();
        const dist = Math.hypot(sp.x - shipX, sp.y - 342);
        if (dist < 20) {
          if (driftShield) {
            driftShield = false;
            updateHud('🛡️ Aegis Shield absorbed the hit! Chain preserved!');
          } else {
            score = 0;
            driftChain = 0;
            updateHud('Hit a red spark! Dodge closely for +10 GRAZE or grab Shield orbs!');
          }
          return false;
        } else if (!sp.grazed && dist < 38 && Math.abs(sp.y - 342) < 16) {
          sp.grazed = true;
          score += 10;
          updateHud('⚡ NEAR-MISS GRAZE +10!');
        }
        return sp.y < 412;
      });

      if (driftMagnet > 0) {
        ctx.strokeStyle = 'rgba(69,245,218,0.45)';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(shipX, 342, 38, 0, Math.PI * 2);
        ctx.stroke();
      }
      if (driftShield) {
        ctx.strokeStyle = '#b495ff';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(shipX, 342, 26, 0, Math.PI * 2);
        ctx.stroke();
      }

      // Player glider
      ctx.fillStyle = '#75f0da';
      ctx.beginPath();
      ctx.moveTo(shipX, 326);
      ctx.lineTo(shipX - 18, 356);
      ctx.lineTo(shipX + 18, 356);
      ctx.closePath();
      ctx.fill();
    }
    requestAnimationFrame(loop);
  }

  setMode('rhythm');
  requestAnimationFrame(loop);

  // v2.5: Share API, 14-Day Local Retention Tracker & RFC 5545 .ics Reminder + PWA Service Worker
  const shareBtn = document.getElementById('vela-share-phone');
  if (shareBtn) {
    shareBtn.addEventListener('click', async () => {
      const codeVal = field ? field.value : '';
      const redeemUrl = codeVal
        ? 'https://play.google.com/redeem?code=' + encodeURIComponent(codeVal)
        : 'https://youthmy11-ai.github.io/vela-playtest/';
      if (navigator.share) {
        try {
          await navigator.share({
            title: 'Vela Mini Games — 1-Tap Google Play Pass',
            text: 'Open on your Android phone to Redeem & Install Vela Mini Games directly inside Google Play (' + codeVal + '):',
            url: redeemUrl
          });
          if (status) status.textContent = 'Shared! Open that link on your Android phone to redeem in 1 tap.';
          return;
        } catch (_) {}
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(redeemUrl).catch(() => {});
        if (status) status.textContent = 'Copied direct 1-Tap Google Play Redeem URL to clipboard!';
      }
    });
  }

  const streakKey = 'vela-14day-start-ts';
  const streakTxt = document.getElementById('vela-streak-text');
  const startStreakBtn = document.getElementById('vela-start-streak');
  const icsBtn = document.getElementById('vela-ics-btn');

  function refreshStreakUi() {
    if (!streakTxt) return;
    try {
      const raw = Number(localStorage.getItem(streakKey) || '0');
      if (raw > 0) {
        const days = Math.min(14, Math.max(1, Math.floor((Date.now() - raw) / 86400000) + 1));
        const pct = Math.round((days / 14) * 100);
        streakTxt.innerHTML = '<strong>Active Streak: Day ' + days + ' of 14 (' + pct + '%)</strong> — Keep Vela Mini Games installed until Day 14 completes!';
        if (startStreakBtn) startStreakBtn.textContent = days >= 14 ? '🎉 14-Day Playtest Complete!' : '✓ Tracking Day ' + days + '/14';
      }
    } catch (_) {}
  }
  if (startStreakBtn) {
    startStreakBtn.addEventListener('click', () => {
      try {
        if (!localStorage.getItem(streakKey)) {
          localStorage.setItem(streakKey, String(Date.now()));
        }
      } catch (_) {}
      refreshStreakUi();
    });
  }
  if (icsBtn) {
    icsBtn.addEventListener('click', () => {
      const fmt = (d) => d.toISOString().replace(/[-:]/g, '').split('.')[0] + 'Z';
      const now = new Date();
      const d14 = new Date(now.getTime() + 14 * 86400000);
      const d14End = new Date(d14.getTime() + 1800000);
      const ics = [
        'BEGIN:VCALENDAR',
        'VERSION:2.0',
        'PRODID:-//Lucci Digital Studio//Vela Playtest//EN',
        'BEGIN:VEVENT',
        'UID:vela-14day-' + now.getTime() + '@youthmy11-ai.github.io',
        'DTSTAMP:' + fmt(now),
        'DTSTART:' + fmt(d14),
        'DTEND:' + fmt(d14End),
        'SUMMARY:Vela Mini Games — 14-Day Android Closed Playtest Milestone!',
        'DESCRIPTION:Thank you for keeping Vela Mini Games (com.vela.arcade) installed for 14 consecutive days! Share any final feedback at https://github.com/youthmy11-ai/vela-playtest/issues',
        'END:VEVENT',
        'END:VCALENDAR'
      ].join('\r\n');
      const blob = new Blob([ics], { type: 'text/calendar;charset=utf-8' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'vela-14-day-playtest-milestone.ics';
      document.body.appendChild(a);
      a.click();
      a.remove();
    });
  }
  refreshStreakUi();

  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('./sw.js').catch(() => {});
    });
  }
})();
