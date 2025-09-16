from rest_framework import serializers
from core.models import Task, User
from django.utils import timezone

class UserBasicSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['uid', 'username', 'full_name', 'email']

class TaskSerializer(serializers.ModelSerializer):
    assigned_to = UserBasicSerializer(read_only=True)
    assigned_by = UserBasicSerializer(read_only=True)

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'due_date', 'status',
            'completion_report', 'worked_hours', 'created_at',
            'updated_at', 'assigned_to', 'assigned_by'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class TaskCompletionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['status', 'completion_report', 'worked_hours']
        
    def validate(self, data):
        """
        Validate that completion_report and worked_hours are provided when status is 'completed'.
        """
        if data.get('status') == 'completed':
            if not data.get('completion_report'):
                raise serializers.ValidationError({
                    'completion_report': 'Completion report is required when marking a task as completed.'
                })
            if not data.get('worked_hours'):
                raise serializers.ValidationError({
                    'worked_hours': 'Number of worked hours is required when marking a task as completed.'
                })
            if data.get('worked_hours') <= 0:
                raise serializers.ValidationError({
                    'worked_hours': 'Worked hours must be greater than 0.'
                })
        elif data.get('status') not in ['pending', 'in_progress', 'completed']:
            raise serializers.ValidationError({
                'status': 'Invalid status. Must be one of: pending, in_progress, completed'
            })
        return data

    def update(self, instance, validated_data):
        if validated_data.get('status') == 'completed':
            instance.completed_at = timezone.now()
        instance.status = validated_data.get('status', instance.status)
        instance.completion_report = validated_data.get('completion_report', instance.completion_report)
        instance.worked_hours = validated_data.get('worked_hours', instance.worked_hours)
        instance.save()
        return instance


class TaskReportSerializer(serializers.ModelSerializer):
    assigned_to = UserBasicSerializer(read_only=True)
    completed_at = serializers.DateTimeField(read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id','title','assigned_to','completion_report',
            'worked_hours','completed_at','due_date'
        ]

    