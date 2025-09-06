// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'channel.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

Channel _$ChannelFromJson(Map<String, dynamic> json) => Channel(
      id: json['id'] as String,
      name: json['name'] as String,
      description: json['description'] as String?,
      type: json['type'] as String? ?? 'group',
      usersCount: (json['users_count'] as num?)?.toInt() ?? 0,
      isActive: json['is_active'] as bool? ?? true,
      createdAt: DateTime.parse(json['created_at'] as String),
      updatedAt: DateTime.parse(json['updated_at'] as String),
    );

Map<String, dynamic> _$ChannelToJson(Channel instance) => <String, dynamic>{
      'id': instance.id,
      'name': instance.name,
      'description': instance.description,
      'type': instance.type,
      'users_count': instance.usersCount,
      'is_active': instance.isActive,
      'created_at': instance.createdAt.toIso8601String(),
      'updated_at': instance.updatedAt.toIso8601String(),
    };

ChannelUser _$ChannelUserFromJson(Map<String, dynamic> json) => ChannelUser(
      id: json['id'] as String,
      username: json['username'] as String,
      displayName: json['display_name'] as String,
      status: json['status'] as String? ?? 'online',
      lastSeen: json['last_seen'] == null
          ? null
          : DateTime.parse(json['last_seen'] as String),
    );

Map<String, dynamic> _$ChannelUserToJson(ChannelUser instance) =>
    <String, dynamic>{
      'id': instance.id,
      'username': instance.username,
      'display_name': instance.displayName,
      'status': instance.status,
      'last_seen': instance.lastSeen?.toIso8601String(),
    };

ChannelListResponse _$ChannelListResponseFromJson(Map<String, dynamic> json) =>
    ChannelListResponse(
      channels: (json['channels'] as List<dynamic>)
          .map((e) => Channel.fromJson(e as Map<String, dynamic>))
          .toList(),
      total: (json['total'] as num).toInt(),
    );

Map<String, dynamic> _$ChannelListResponseToJson(
        ChannelListResponse instance) =>
    <String, dynamic>{
      'channels': instance.channels,
      'total': instance.total,
    };

ChannelUsersResponse _$ChannelUsersResponseFromJson(
        Map<String, dynamic> json) =>
    ChannelUsersResponse(
      users: (json['users'] as List<dynamic>)
          .map((e) => ChannelUser.fromJson(e as Map<String, dynamic>))
          .toList(),
      total: (json['total'] as num).toInt(),
    );

Map<String, dynamic> _$ChannelUsersResponseToJson(
        ChannelUsersResponse instance) =>
    <String, dynamic>{
      'users': instance.users,
      'total': instance.total,
    };
