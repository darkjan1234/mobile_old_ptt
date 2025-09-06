import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/channel_provider.dart';
import '../providers/audio_provider.dart';
import '../utils/app_theme.dart';

class PTTButton extends StatefulWidget {
  const PTTButton({super.key});

  @override
  State<PTTButton> createState() => _PTTButtonState();
}

class _PTTButtonState extends State<PTTButton> with TickerProviderStateMixin {
  late AnimationController _scaleController;
  late AnimationController _pulseController;
  late Animation<double> _scaleAnimation;
  late Animation<double> _pulseAnimation;

  @override
  void initState() {
    super.initState();
    
    _scaleController = AnimationController(
      duration: const Duration(milliseconds: 150),
      vsync: this,
    );
    
    _pulseController = AnimationController(
      duration: const Duration(milliseconds: 1000),
      vsync: this,
    );
    
    _scaleAnimation = Tween<double>(
      begin: 1.0,
      end: 1.1,
    ).animate(CurvedAnimation(
      parent: _scaleController,
      curve: Curves.easeInOut,
    ));
    
    _pulseAnimation = Tween<double>(
      begin: 1.0,
      end: 1.2,
    ).animate(CurvedAnimation(
      parent: _pulseController,
      curve: Curves.easeInOut,
    ));
  }

  @override
  void dispose() {
    _scaleController.dispose();
    _pulseController.dispose();
    super.dispose();
  }

  void _startRecording() async {
    final channelProvider = context.read<ChannelProvider>();
    final audioProvider = context.read<AudioProvider>();
    
    if (channelProvider.currentChannel == null) {
      _showError('Please select a channel first');
      return;
    }
    
    _scaleController.forward();
    _pulseController.repeat(reverse: true);
    
    await audioProvider.startRecording();
  }

  void _stopRecording() async {
    final channelProvider = context.read<ChannelProvider>();
    final audioProvider = context.read<AudioProvider>();
    
    _scaleController.reverse();
    _pulseController.stop();
    _pulseController.reset();
    
    if (channelProvider.currentChannel != null) {
      await audioProvider.stopRecording(channelProvider.currentChannel!.id);
    }
  }

  void _showError(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        backgroundColor: Colors.red,
        duration: const Duration(seconds: 3),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Consumer2<ChannelProvider, AudioProvider>(
      builder: (context, channelProvider, audioProvider, child) {
        final currentChannel = channelProvider.currentChannel;
        final isActive = audioProvider.isActive;
        final canTransmit = currentChannel != null && !audioProvider.isTransmitting;
        
        return Column(
          children: [
            // PTT Button
            GestureDetector(
              onTapDown: canTransmit ? (_) => _startRecording() : null,
              onTapUp: canTransmit ? (_) => _stopRecording() : null,
              onTapCancel: canTransmit ? () => _stopRecording() : null,
              child: AnimatedBuilder(
                animation: Listenable.merge([_scaleAnimation, _pulseAnimation]),
                builder: (context, child) {
                  return Transform.scale(
                    scale: _scaleAnimation.value * (audioProvider.isRecording ? _pulseAnimation.value : 1.0),
                    child: Container(
                      width: 120,
                      height: 120,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        color: isActive ? Colors.red : (canTransmit ? AppTheme.buttonSecondary : Colors.grey.shade300),
                        boxShadow: [
                          if (isActive)
                            BoxShadow(
                              color: Colors.red.withOpacity(0.3),
                              blurRadius: 20,
                              spreadRadius: 5,
                            ),
                        ],
                      ),
                      child: Icon(
                        Icons.mic,
                        size: 48,
                        color: isActive ? Colors.white : (canTransmit ? AppTheme.textSecondary : Colors.grey.shade500),
                      ),
                    ),
                  );
                },
              ),
            ),
            
            const SizedBox(height: 16),
            
            // Status Text
            _buildStatusText(audioProvider, currentChannel),
            
            const SizedBox(height: 8),
            
            // Current Channel Display
            if (currentChannel != null)
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                decoration: BoxDecoration(
                  color: AppTheme.textPrimary,
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Text(
                  currentChannel.name,
                  style: const TextStyle(
                    color: Colors.white,
                    fontSize: 14,
                    fontWeight: FontWeight.w500,
                  ),
                ),
              ),
            
            // Error Display
            if (audioProvider.error != null)
              Container(
                margin: const EdgeInsets.only(top: 8),
                padding: const EdgeInsets.all(8),
                decoration: BoxDecoration(
                  color: Colors.red.shade50,
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: Colors.red.shade200),
                ),
                child: Text(
                  'Error: ${audioProvider.error}',
                  style: TextStyle(
                    color: Colors.red.shade700,
                    fontSize: 12,
                  ),
                  textAlign: TextAlign.center,
                ),
              ),
          ],
        );
      },
    );
  }

  Widget _buildStatusText(AudioProvider audioProvider, currentChannel) {
    if (audioProvider.isRecording) {
      return Column(
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Container(
                width: 8,
                height: 8,
                decoration: const BoxDecoration(
                  color: Colors.red,
                  shape: BoxShape.circle,
                ),
              ),
              const SizedBox(width: 8),
              Text(
                'Speaking... (${audioProvider.recordingDuration.toStringAsFixed(1)}s)',
                style: const TextStyle(
                  color: Colors.red,
                  fontSize: 16,
                  fontWeight: FontWeight.w600,
                ),
              ),
            ],
          ),
          const SizedBox(height: 4),
          const Text(
            '(Release to Stop)',
            style: TextStyle(
              color: AppTheme.textSecondary,
              fontSize: 12,
            ),
          ),
        ],
      );
    }
    
    if (audioProvider.isTransmitting) {
      return Row(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Container(
            width: 8,
            height: 8,
            decoration: const BoxDecoration(
              color: Colors.blue,
              shape: BoxShape.circle,
            ),
          ),
          const SizedBox(width: 8),
          const Text(
            'Transmitting...',
            style: TextStyle(
              color: Colors.blue,
              fontSize: 16,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      );
    }
    
    if (currentChannel == null) {
      return const Text(
        'Select a channel to transmit',
        style: TextStyle(
          color: AppTheme.textSecondary,
          fontSize: 14,
        ),
      );
    }
    
    return const Text(
      'Hold to speak',
      style: TextStyle(
        color: AppTheme.textSecondary,
        fontSize: 14,
      ),
    );
  }
}
