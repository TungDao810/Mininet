from mininet.net import Mininet
from mininet.cli import CLI
from mininet.topo import Topo
from mininet.node import OVSSwitch
from mininet.node import Controller
from mininet.node import RemoteController
from mininet.node import Host
from mininet.node import OVSKernelSwitch
from mininet.link import TCLink
from mininet.node import OVSSwitch
from mininet.node import Node
from mininet.log import setLogLevel, info


class CustomNode (Node):
    def config(self, **params):
        super(CustomNode, self).config(**params)
        self.cmd('sysctl -w net.ipv4.ip_forward=1')

    def terminate(self):
        self.cmd('sysctl -w net.ipv4.ip_forward=0')
        super(CustomNode, self).terminate()


class CustomNet(Topo):
    def build(self, **opts):
        # Hosts
        h1 = self.addHost('h1', cls=Host, ip='192.1.1.20/24',
                          defaultRoute='via 192.1.1.1')
        h2 = self.addHost('h2', cls=Host, ip='192.1.1.21/24',
                          defaultRoute='via 192.1.1.1')
        h3 = self.addHost('h3', cls=Host, ip='192.1.2.20/24',
                          defaultRoute='via 192.1.2.1')
        h4 = self.addHost('h4', cls=Host, ip='192.1.2.21/24',
                          defaultRoute='via 192.1.2.1')
        h5 = self.addHost('h5', cls=Host, ip='192.1.3.20/24',
                          defaultRoute='via 192.1.3.1')
        h6 = self.addHost('h6', cls=Host, ip='192.1.3.21/24',
                          defaultRoute='via 192.1.3.1')

        # Routers
        r1 = self.addNode('r1', cls=CustomNode)
        # r1.addIntf('r1-etho1')
        r2 = self.addNode('r2', cls=CustomNode)
        r3 = self.addNode('r3', cls=CustomNode)

        # Switch
        s1 = self.addSwitch('s1', cls=OVSKernelSwitch)
        s2 = self.addSwitch('s2', cls=OVSSwitch)
        s3 = self.addSwitch('s3', cls=OVSSwitch)

        '''
        # Links
        self.addLink(h1, s1, intfName1='h1-eth0', params1={
                     'ip': '192.1.1.20/24'}, intfName2='r1-eth0', params2={'ip': '192.1.1.1/24'})
        self.addLink(h2, s1, intfName1='h2-eth0', params1={
                     'ip': '192.1.1.21/24'}, intfName2='r1-eth1', params2={'ip': '192.1.1.2/24'})
        self.addLink(h3, s2, intfName1='h3-eth0', params1={
                     'ip': '192.2.1.20/24'}, intfName2='r2-eth0', params2={'ip': '192.2.1.1/24'})
        self.addLink(h4, s2, intfName1='h4-eth0', params1={
                     'ip': '192.2.2.20/24'}, intfName2='r2-eth1', params2={'ip': '192.2.2.1/24'})
        '''

        # Add link between host and switch
        self.addLink(h1, s1, intfName1='h1-eth0',
                     params1={'ip': '192.1.1.20/24'})
        self.addLink(h2, s1, intfName1='h2-eth0',
                     params1={'ip': '192.1.1.21/24'})

        self.addLink(h3, s2, intfName1='h3-eth0',
                     params1={'ip': '192.1.2.20/24'}, intfName2='s2-eth0')
        self.addLink(h4, s2, intfName1='h4-eth0',
                     params1={'ip': '192.1.2.21/24'}, intfName2='s2-eth1')

        self.addLink(h5, s3, intfName1='h5-eth0',
                     params1={'ip': '192.1.3.20/24'}, intfName2='s3-eth0')
        self.addLink(h6, s3, intfName1='h6-eth0',
                     params1={'ip': '192.1.3.21/24'}, intfName2='s3-eth1')

        # Add link between switch and router
        self.addLink(r1, s1, intfName1='r1-eth0',
                     intfName2='s1-eth3')

        self.addLink(r2, s2, intfName1='r2-eth0',
                     params1={'ip': '192.1.2.1/24'}, intfName2='s2-eth3')
        self.addLink(r3, s3, intfName1='r3-eth0',
                     intfName2='s3-eth3')

        # Add link between routers

        self.addLink(r1, r2, intfName1='r1-eth1', intfName2='r2-eth1')
        self.addLink(r2, r3, intfName1='r2-eth2', intfName2='r3-eth1')


def run():

    net = Mininet(topo=CustomNet(), switch=OVSKernelSwitch,
                  link=TCLink, controller=None)
    '''
    net['h1'].cmd(
        'route add -net 192.1.1.0 netmask 255.255.255.0 gw 192.1.1.1')
    net['h1'].cmd(
        'route add -net 192.2.2.0 netmask 255.255.255.0 gw 192.1.2.1')
    net['h1'].cmd(
        'route add -net 192.2.3.0 netmask 255.255.255.0 gw 192.1.3.1')

    net['h2'].cmd(
        'route add -net 192.1.1.0 netmask 255.255.255.0 gw 192.1.1.1')
    net['h2'].cmd(
        'route add -net 192.2.2.0 netmask 255.255.255.0 gw 192.1.2.1')
    net['h2'].cmd(
        'route add -net 192.2.3.0 netmask 255.255.255.0 gw 192.1.3.1')

    net['h2'].cmd(
        'route add -net 192.1.1.0 netmask 255.255.255.0 gw 192.1.2.1')
    net['h2'].cmd(
        'route add -net 192.2.1.0 netmask 255.255.255.0 gw 192.2.2.1')
    net['r1'].cmd('ip route add 192.2.1.0/24 dev r1-eth0')
    net['r1'].cmd('ip route add 192.2.2.0/24 dev r1-eth1')
    net['r2'].cmd('ip route add 192.1.1.0/24 dev r2-eth0')
    net['r2'].cmd('ip route add 192.1.2.0/24 dev r2-eth1')
    '''
    # Set IP address to 0 for routers
    net['r1'].cmd("ifconfig r1-eth0 0")
    net['r1'].cmd("ifconfig r1-eth1 0")
    net['r2'].cmd("ifconfig r2-eth0 0")
    net['r2'].cmd("ifconfig r2-eth1 0")
    net['r2'].cmd("ifconfig r2-eth2 0")
    net['r3'].cmd("ifconfig r3-eth0 0")
    net['r3'].cmd("ifconfig r3-eth1 0")

    # Set IP adress for routers
    net['r1'].cmd("ip addr add 192.1.1.1/24 brd + dev r1-eth0")
    net['r1'].cmd("ip addr add 192.1.4.1/24 brd + dev r1-eth1")
    net['r2'].cmd("ip addr add 192.1.2.1/24 brd + dev r2-eth0")
    net['r2'].cmd("ip addr add 192.1.4.2/24 brd + dev r2-eth1")
    net['r2'].cmd("ip addr add 192.1.5.1/24 brd + dev r2-eth2")
    net['r3'].cmd("ip addr add 192.1.3.1/24 brd + dev r3-eth0")
    net['r3'].cmd("ip addr add 192.1.5.2/24 brd + dev r3-eth1")

    net.start()
    '''
    net['r1'].cmd('ifconfig r1-eth0 192.1.1.1/24 up') # 192.1.1.0 network
    net['r1'].cmd('ifconfig r1-eth1 192.1.4.1/24 up')  # 192.1.4.0 network
    net['r2'].cmd('ifconfig r2-eth0 192.1.2.1/24 up')  # 192.1.2.0 network
    net['r2'].cmd('ifconfig r2-eth1 192.1.4.2/24 up')  # 192.1.4.0 network
    net['r2'].cmd('ifconfig r2-eth2 192.1.5.1/24 up')  # 192.1.5.0 network
    net['r3'].cmd('ifconfig r3-eth0 192.1.3.1/24 up')  # 192.1.3.0 network
    net['r3'].cmd('ifconfig r3-eth1 192.1.5.2/24 up')  # 192.1.5.0 network
    '''

    # Set the OVSkernelswitch to standalone mode
    net['s1'].cmd('ovs-vsctl set-fail-mode s1 standalone')
    net['s1'].cmd('ovs-vsctl del-controller s1')

    net['s2'].cmd('ovs-vsctl set-fail-mode s2 standalone')
    net['s2'].cmd('ovs-vsctl del-controller s2')

    net['s3'].cmd('ovs-vsctl set-fail-mode s3 standalone')
    net['s3'].cmd('ovs-vsctl del-controller s3')

    # Static routing
    net['r1'].cmd('ip route add 192.1.2.0/24 via 192.1.4.2')
    net['r1'].cmd('ip route add 192.1.3.0/24 via 192.1.4.2')
    net['r1'].cmd('ip route add 192.1.5.0/24 via 192.1.4.2')

    net['r2'].cmd('ip route add 192.1.1.0/24 via 192.1.4.1')
    net['r2'].cmd('ip route add 192.1.3.0/24 via 192.1.5.2')

    net['r3'].cmd('ip route add 192.1.2.0/24 via 192.1.5.1')
    net['r3'].cmd('ip route add 192.1.1.0/24 via 192.1.5.1')
    net['r3'].cmd('ip route add 192.1.4.0/24 via 192.1.5.1')

    '''
    net['h1'].cmd('ifconfig h1-eth0 192.1.1.20/24 up')
    net['h1'].cmd('route add default gw 192.1.1.1')
    net['r1'].cmd('ifconfig r1-eth0 192.1.1.1/24 up')
    '''

    '''
    net['h1'].cmd(
        'route add -net 192.1.1.0 netmask 255.255.255.0 gw 192.1.1.1')
    net['r1'].cmd('ifconfig r1-eth0 192.1.1.1/24 up')
    '''
    CLI(net)
    net.stop()


if __name__ == "__main__":
    setLogLevel('info')
    run()
