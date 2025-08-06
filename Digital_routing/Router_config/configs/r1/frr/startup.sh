#!/bin/bash

#Start zebra and ripd and bgp in background
/usr/lib/frr/zebra -d
/usr/lib/frr/bgpd -d
/usr/lib/frr/ospfd -d

sleep 2
#Load config from /etc/frr/frr.conf
vtysh -b

#Prevent the container to shutdown
tail -f /dev/null

