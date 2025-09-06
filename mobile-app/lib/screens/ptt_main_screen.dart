import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../widgets/ptt_button.dart';
import '../widgets/channel_list.dart';
import '../widgets/user_list.dart';
import '../widgets/message_history.dart';
import '../services/zello_service.dart';

class PTTMainScreen extends StatefulWidget {
  final String username;
  final String displayName;
  
  const PTTMainScreen({
    super.key,
    required this.username,
    required this.displayName,
  });

  @override
  State<PTTMainScreen> createState() => _PTTMainScreenState();
}

class _PTTMainScreenState extends State<PTTMainScreen> with TickerProviderStateMixin {
  int _selectedIndex = 0;
  String _selectedChannel = 'Everyone';
  String _selectedChannelId = '1';
  bool _isTransmitting = false;
  bool _isMuted = false;
  bool _isConnected = false;
  bool _isLoading = true;
  late TabController _tabController;

  final ZelloService _zelloService = ZelloService();

  List<Map<String, dynamic>> _channels = [];
  List<Map<String, dynamic>> _users = [];
  List<Map<String, dynamic>> _messages = [];

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 3, vsync: this);
    _initializeZelloConnection();
  }

  Future<void> _initializeZelloConnection() async {
    setState(() {
      _isLoading = true;
    });

    try {
      // Check connection
      _isConnected = await _zelloService.isConnected();

      if (_isConnected) {
        // Load real data from Zello APIs
        await _loadChannels();
        await _loadUsers();
        await _loadMessages();
      }
    } catch (e) {
      print('Error initializing Zello connection: $e');
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }

  Future<void> _loadChannels() async {
    try {
      final channels = await _zelloService.getChannels();
      setState(() {
        _channels = channels;
        if (_channels.isNotEmpty) {
          _selectedChannel = _channels[0]['name'];
          _selectedChannelId = _channels[0]['id'];
        }
      });
    } catch (e) {
      print('Error loading channels: $e');
    }
  }

  Future<void> _loadUsers() async {
    try {
      final users = await _zelloService.getUsers();
      setState(() {
        _users = users;
      });
    } catch (e) {
      print('Error loading users: $e');
    }
  }

  Future<void> _loadMessages() async {
    try {
      final messages = await _zelloService.getMessageHistory(_selectedChannelId);
      setState(() {
        _messages = messages;
      });
    } catch (e) {
      print('Error loading messages: $e');
    }
  }

  Future<void> _onChannelSelected(String channelName) async {
    final channel = _channels.firstWhere((c) => c['name'] == channelName);
    setState(() {
      _selectedChannel = channelName;
      _selectedChannelId = channel['id'];
    });

    // Join the channel and load its messages
    await _zelloService.joinChannel(_selectedChannelId);
    await _loadMessages();

    HapticFeedback.selectionClick();
  }

  Future<void> _startAudioTransmission() async {
    try {
      // In a real implementation, you would:
      // 1. Start recording audio from microphone
      // 2. Encode audio data
      // 3. Send to Zello API

      print('Starting audio transmission to channel: $_selectedChannel');
      // Simulate audio recording start
    } catch (e) {
      print('Error starting audio transmission: $e');
    }
  }

  Future<void> _stopAudioTransmission() async {
    try {
      // In a real implementation, you would:
      // 1. Stop recording audio
      // 2. Send final audio data to Zello API
      // 3. Update message history

      print('Stopping audio transmission');

      // Simulate sending audio to Zello
      final success = await _zelloService.transmitAudio(
        channelId: _selectedChannelId,
        audioData: 'base64_encoded_audio_data', // This would be real audio data
        duration: 3.0, // Duration in seconds
      );

      if (success) {
        // Reload messages to show the new transmission
        await _loadMessages();
        print('Audio transmitted successfully');
      } else {
        print('Failed to transmit audio');
      }
    } catch (e) {
      print('Error stopping audio transmission: $e');
    }
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFF1E1E1E),
      appBar: AppBar(
        backgroundColor: const Color(0xFF2D2D2D),
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              _selectedChannel,
              style: const TextStyle(
                color: Colors.white,
                fontSize: 18,
                fontWeight: FontWeight.bold,
              ),
            ),
            Text(
              '${_channels.firstWhere((c) => c['name'] == _selectedChannel)['users']} users',
              style: const TextStyle(
                color: Colors.white70,
                fontSize: 12,
              ),
            ),
          ],
        ),
        actions: [
          IconButton(
            icon: Icon(
              _isMuted ? Icons.mic_off : Icons.mic,
              color: _isMuted ? Colors.red : Colors.white,
            ),
            onPressed: () {
              setState(() {
                _isMuted = !_isMuted;
              });
              HapticFeedback.lightImpact();
            },
          ),
          IconButton(
            icon: const Icon(Icons.settings, color: Colors.white),
            onPressed: () {
              // Settings
            },
          ),
        ],
        bottom: TabBar(
          controller: _tabController,
          indicatorColor: Colors.green,
          labelColor: Colors.white,
          unselectedLabelColor: Colors.white54,
          tabs: const [
            Tab(text: 'Channels'),
            Tab(text: 'Users'),
            Tab(text: 'History'),
          ],
        ),
      ),
      body: Column(
        children: [
          // Status Bar
          Container(
            width: double.infinity,
            padding: const EdgeInsets.symmetric(vertical: 8, horizontal: 16),
            color: const Color(0xFF2D2D2D),
            child: Row(
              children: [
                Container(
                  width: 8,
                  height: 8,
                  decoration: const BoxDecoration(
                    color: Colors.green,
                    shape: BoxShape.circle,
                  ),
                ),
                const SizedBox(width: 8),
                Text(
                  _isTransmitting
                    ? 'Transmitting to Zello...'
                    : _isConnected
                      ? 'Connected to Zello Work'
                      : 'Connecting...',
                  style: const TextStyle(
                    color: Colors.white,
                    fontSize: 14,
                  ),
                ),
                const Spacer(),
                Text(
                  widget.displayName,
                  style: const TextStyle(
                    color: Colors.white70,
                    fontSize: 14,
                  ),
                ),
              ],
            ),
          ),
          
          // Content Area
          Expanded(
            child: TabBarView(
              controller: _tabController,
              children: [
                // Channels Tab
                _isLoading
                  ? const Center(child: CircularProgressIndicator(color: Colors.green))
                  : ChannelList(
                      channels: _channels,
                      selectedChannel: _selectedChannel,
                      onChannelSelected: _onChannelSelected,
                    ),
                
                // Users Tab
                _isLoading
                  ? const Center(child: CircularProgressIndicator(color: Colors.green))
                  : UserList(
                      users: _users,
                      currentUser: widget.username,
                    ),

                // History Tab
                _isLoading
                  ? const Center(child: CircularProgressIndicator(color: Colors.green))
                  : MessageHistory(
                      messages: _messages,
                    ),
              ],
            ),
          ),
          
          // PTT Button Area
          Container(
            padding: const EdgeInsets.all(20),
            decoration: const BoxDecoration(
              color: Color(0xFF2D2D2D),
              borderRadius: BorderRadius.only(
                topLeft: Radius.circular(20),
                topRight: Radius.circular(20),
              ),
            ),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                // Channel Info
                Container(
                  padding: const EdgeInsets.symmetric(vertical: 8, horizontal: 16),
                  decoration: BoxDecoration(
                    color: const Color(0xFF3D3D3D),
                    borderRadius: BorderRadius.circular(20),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const Icon(
                        Icons.radio,
                        color: Colors.green,
                        size: 16,
                      ),
                      const SizedBox(width: 8),
                      Text(
                        _selectedChannel,
                        style: const TextStyle(
                          color: Colors.white,
                          fontSize: 14,
                          fontWeight: FontWeight.w500,
                        ),
                      ),
                    ],
                  ),
                ),
                
                const SizedBox(height: 20),
                
                // PTT Button
                PTTButton(
                  isTransmitting: _isTransmitting,
                  isMuted: _isMuted,
                  onPressStart: () async {
                    if (!_isMuted && _isConnected) {
                      setState(() {
                        _isTransmitting = true;
                      });
                      HapticFeedback.heavyImpact();
                      // Start real audio transmission to Zello
                      await _startAudioTransmission();
                    }
                  },
                  onPressEnd: () async {
                    setState(() {
                      _isTransmitting = false;
                    });
                    HapticFeedback.lightImpact();
                    // Stop real audio transmission to Zello
                    await _stopAudioTransmission();
                  },
                ),
                
                const SizedBox(height: 16),
                
                // Instructions
                Text(
                  _isMuted 
                    ? 'Microphone is muted'
                    : _isTransmitting 
                      ? 'Release to stop talking'
                      : 'Hold to talk',
                  style: TextStyle(
                    color: _isMuted ? Colors.red : Colors.white70,
                    fontSize: 14,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
