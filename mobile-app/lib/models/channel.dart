import 'package:json_annotation/json_annotation.dart';

part 'channel.g.dart';

@JsonSerializable()
class Channel {
  final String id;
  final String name;
  final String? description;
  final String type;
  @JsonKey(name: 'users_count')
  final int usersCount;
  @JsonKey(name: 'is_active')
  final bool isActive;
  @JsonKey(name: 'created_at')
  final DateTime createdAt;
  @JsonKey(name: 'updated_at')
  final DateTime updatedAt;

  const Channel({
    required this.id,
    required this.name,
    this.description,
    this.type = 'group',
    this.usersCount = 0,
    this.isActive = true,
    required this.createdAt,
    required this.updatedAt,
  });

  factory Channel.fromJson(Map<String, dynamic> json) => _$ChannelFromJson(json);
  Map<String, dynamic> toJson() => _$ChannelToJson(this);

  Channel copyWith({
    String? id,
    String? name,
    String? description,
    String? type,
    int? usersCount,
    bool? isActive,
    DateTime? createdAt,
    DateTime? updatedAt,
  }) {
    return Channel(
      id: id ?? this.id,
      name: name ?? this.name,
      description: description ?? this.description,
      type: type ?? this.type,
      usersCount: usersCount ?? this.usersCount,
      isActive: isActive ?? this.isActive,
      createdAt: createdAt ?? this.createdAt,
      updatedAt: updatedAt ?? this.updatedAt,
    );
  }

  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
      other is Channel && runtimeType == other.runtimeType && id == other.id;

  @override
  int get hashCode => id.hashCode;

  @override
  String toString() {
    return 'Channel{id: $id, name: $name, type: $type, usersCount: $usersCount}';
  }
}

@JsonSerializable()
class ChannelUser {
  final String id;
  final String username;
  @JsonKey(name: 'display_name')
  final String displayName;
  final String status;
  @JsonKey(name: 'last_seen')
  final DateTime? lastSeen;

  const ChannelUser({
    required this.id,
    required this.username,
    required this.displayName,
    this.status = 'online',
    this.lastSeen,
  });

  factory ChannelUser.fromJson(Map<String, dynamic> json) => _$ChannelUserFromJson(json);
  Map<String, dynamic> toJson() => _$ChannelUserToJson(this);

  ChannelUser copyWith({
    String? id,
    String? username,
    String? displayName,
    String? status,
    DateTime? lastSeen,
  }) {
    return ChannelUser(
      id: id ?? this.id,
      username: username ?? this.username,
      displayName: displayName ?? this.displayName,
      status: status ?? this.status,
      lastSeen: lastSeen ?? this.lastSeen,
    );
  }

  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
      other is ChannelUser && runtimeType == other.runtimeType && id == other.id;

  @override
  int get hashCode => id.hashCode;
}

@JsonSerializable()
class ChannelListResponse {
  final List<Channel> channels;
  final int total;

  const ChannelListResponse({
    required this.channels,
    required this.total,
  });

  factory ChannelListResponse.fromJson(Map<String, dynamic> json) => _$ChannelListResponseFromJson(json);
  Map<String, dynamic> toJson() => _$ChannelListResponseToJson(this);
}

@JsonSerializable()
class ChannelUsersResponse {
  final List<ChannelUser> users;
  final int total;

  const ChannelUsersResponse({
    required this.users,
    required this.total,
  });

  factory ChannelUsersResponse.fromJson(Map<String, dynamic> json) => _$ChannelUsersResponseFromJson(json);
  Map<String, dynamic> toJson() => _$ChannelUsersResponseToJson(this);
}
