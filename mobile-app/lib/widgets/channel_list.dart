import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/channel_provider.dart';
import '../models/channel.dart';
import '../utils/app_theme.dart';

class ChannelList extends StatelessWidget {
  const ChannelList({super.key});

  @override
  Widget build(BuildContext context) {
    return Consumer<ChannelProvider>(
      builder: (context, channelProvider, child) {
        if (channelProvider.isLoading && channelProvider.channels.isEmpty) {
          return const Center(
            child: Padding(
              padding: EdgeInsets.all(32),
              child: CircularProgressIndicator(),
            ),
          );
        }

        if (channelProvider.error != null) {
          return _buildErrorWidget(context, channelProvider);
        }

        if (channelProvider.channels.isEmpty) {
          return _buildEmptyWidget();
        }

        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Talk Group',
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                color: AppTheme.textPrimary,
                fontWeight: FontWeight.w600,
              ),
            ),
            const SizedBox(height: 16),
            ...channelProvider.channels.map((channel) => 
              _buildChannelItem(context, channel, channelProvider)
            ),
          ],
        );
      },
    );
  }

  Widget _buildChannelItem(BuildContext context, Channel channel, ChannelProvider channelProvider) {
    final isSelected = channelProvider.currentChannel?.id == channel.id;
    
    return Container(
      margin: const EdgeInsets.only(bottom: 8),
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          onTap: () => _handleChannelTap(context, channel, channelProvider),
          borderRadius: BorderRadius.circular(12),
          child: Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              border: Border.all(
                color: isSelected ? AppTheme.primaryGreen : Colors.grey.shade300,
                width: 2,
              ),
              borderRadius: BorderRadius.circular(12),
              color: isSelected ? AppTheme.primaryGreen.withOpacity(0.05) : Colors.transparent,
            ),
            child: Row(
              children: [
                // Channel icon
                Container(
                  padding: const EdgeInsets.all(8),
                  decoration: BoxDecoration(
                    color: isSelected ? AppTheme.primaryGreen.withOpacity(0.1) : Colors.grey.shade100,
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Icon(
                    Icons.volume_up,
                    size: 20,
                    color: isSelected ? AppTheme.primaryGreen : AppTheme.textSecondary,
                  ),
                ),
                
                const SizedBox(width: 12),
                
                // Channel info
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        channel.name,
                        style: TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.w600,
                          color: isSelected ? AppTheme.primaryGreen : AppTheme.textPrimary,
                        ),
                      ),
                      if (channel.description != null)
                        Text(
                          channel.description!,
                          style: TextStyle(
                            fontSize: 14,
                            color: isSelected ? AppTheme.primaryGreen.withOpacity(0.8) : AppTheme.textSecondary,
                          ),
                        ),
                    ],
                  ),
                ),
                
                // User count and selection indicator
                Row(
                  children: [
                    // User count
                    Row(
                      children: [
                        Icon(
                          Icons.group,
                          size: 16,
                          color: AppTheme.textSecondary,
                        ),
                        const SizedBox(width: 4),
                        Text(
                          '${channel.usersCount}',
                          style: const TextStyle(
                            fontSize: 12,
                            color: AppTheme.textSecondary,
                          ),
                        ),
                      ],
                    ),
                    
                    const SizedBox(width: 8),
                    
                    // Selection indicator
                    if (isSelected)
                      Icon(
                        Icons.check_circle,
                        size: 20,
                        color: AppTheme.primaryGreen,
                      ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildErrorWidget(BuildContext context, ChannelProvider channelProvider) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.red.shade50,
        border: Border.all(color: Colors.red.shade200),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Column(
        children: [
          Icon(
            Icons.error_outline,
            color: Colors.red.shade600,
            size: 32,
          ),
          const SizedBox(height: 8),
          Text(
            channelProvider.error!,
            style: TextStyle(
              color: Colors.red.shade700,
              fontSize: 14,
            ),
            textAlign: TextAlign.center,
          ),
          const SizedBox(height: 12),
          TextButton(
            onPressed: () {
              channelProvider.clearError();
              channelProvider.fetchChannels();
            },
            child: const Text('Try Again'),
          ),
        ],
      ),
    );
  }

  Widget _buildEmptyWidget() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          children: [
            Icon(
              Icons.volume_up,
              size: 48,
              color: Colors.grey.shade300,
            ),
            const SizedBox(height: 16),
            Text(
              'No channels available',
              style: TextStyle(
                color: AppTheme.textSecondary,
                fontSize: 16,
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _handleChannelTap(BuildContext context, Channel channel, ChannelProvider channelProvider) async {
    try {
      channelProvider.clearError();
      await channelProvider.joinChannel(channel.id);
    } catch (e) {
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Failed to join channel: $e'),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }
}
