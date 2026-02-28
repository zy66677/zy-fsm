# This file is part of SpiffWorkflow.
#
# SpiffWorkflow is free software; you can redistribute it and/or
# modify it under the terms of the GNU Lesser General Public
# License as published by the Free Software Foundation; either
# version 3.0 of the License, or (at your option) any later version.
#
# SpiffWorkflow is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public
# License along with this library; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA
# 02110-1301  USA

from .. import operators
# from ..specs.AcquireMutex import AcquireMutex  # Not implemented yet
# from ..specs.Cancel import Cancel  # Not implemented yet
# from ..specs.CancelTask import CancelTask  # Not implemented yet
# from ..specs.Choose import Choose  # Not implemented yet
from ..specs.ExclusiveChoice import ExclusiveChoice
# from ..specs.Execute import Execute  # Not implemented yet
# from ..specs.Gate import Gate  # Not implemented yet
from ..specs.Join import Join
from ..specs.Merge import Merge
from ..specs.MultiChoice import MultiChoice
# from ..specs.MultiInstance import MultiInstance  # Not implemented yet
# from ..specs.ReleaseMutex import ReleaseMutex  # Not implemented yet
from ..specs.Simple import Simple
from ..specs.StartTask import StartTask
# from ..specs.SubWorkflow import SubWorkflow  # Not implemented yet
# from ..specs.ThreadStart import ThreadStart  # Not implemented yet
# from ..specs.ThreadMerge import ThreadMerge  # Not implemented yet
# from ..specs.ThreadSplit import ThreadSplit  # Not implemented yet
# from ..specs.Transform import Transform  # Not implemented yet
# from ..specs.Trigger import Trigger  # Not implemented yet
from ..specs.WorkflowSpec import WorkflowSpec

# Create a list of tag names out of the spec names.
def spec_map():
    return {
        # 'acquire-mutex': AcquireMutex,  # Not implemented yet
        # 'cancel': Cancel,  # Not implemented yet
        # 'cancel-task': CancelTask,  # Not implemented yet
        # 'choose': Choose,  # Not implemented yet
        'exclusive-choice': ExclusiveChoice,
        # 'execute': Execute,  # Not implemented yet
        # 'gate': Gate,  # Not implemented yet
        'join': Join,
        'merge': Merge,
        'multi-choice': MultiChoice,
        # 'multi-instance': MultiInstance,  # Not implemented yet
        # 'release-mutex': ReleaseMutex,  # Not implemented yet
        'simple': Simple,
        'start-task': StartTask,
        # 'sub-workflow': SubWorkflow,  # Not implemented yet
        # 'thread-start': ThreadStart,  # Not implemented yet
        # 'thread-merge': ThreadMerge,  # Not implemented yet
        # 'thread-split': ThreadSplit,  # Not implemented yet
        # 'transform': Transform,  # Not implemented yet
        # 'trigger': Trigger,  # Not implemented yet
        'workflow-spec': WorkflowSpec,
        'task': Simple,
    }

def op_map():
    return {
        'equals':       operators.Equal,
        'not-equals':   operators.NotEqual,
        'less-than':    operators.LessThan,
        'greater-than': operators.GreaterThan,
        'matches':      operators.Match
    }


class Serializer(object):

    def serialize_workflow_spec(self, wf_spec, **kwargs):
        raise NotImplementedError(
            "You must implement the serialize_workflow_spec method.")

    def deserialize_workflow_spec(self, s_state, **kwargs):
        raise NotImplementedError(
            "You must implement the deserialize_workflow_spec method.")

    def serialize_workflow(self, workflow, **kwargs):
        raise NotImplementedError(
            "You must implement the serialize_workflow method.")

    def deserialize_workflow(self, s_state, **kwargs):
        raise NotImplementedError(
            "You must implement the deserialize_workflow method.")
