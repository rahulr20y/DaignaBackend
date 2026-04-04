
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Q
from django.contrib.auth.models import User

from familytree.models import Family, TreeNode, FamilyRelation
from familytree.serializers import FamilySerializer, TreeNodeSerializer, FamilyRelationSerializer
from familytree.enum import GenderType, RelationType

class CheckUniqueFamilyNameAvailability(APIView):
    def get(self, request, format=None):
        unique_name = request.GET.get('unique_name', '')
        available = True
        if unique_name:
            available = not Family.objects.filter(unique_name=unique_name).exists()
        return Response({"message": "Checked availability", "data": {"available": available}})

class FamilyTreeApi(APIView):
    def get(self, request, format=None):
        username = request.GET.get('username', '')
        try:
            user = User.objects.get(username=username)
            root_node = TreeNode.objects.get(user=user)
            family = root_node.family
            family_treenodes = TreeNode.objects.filter(family=family)
            
            result_dict = {}
            for node in family_treenodes:
                result_dict[node.treenodeid] = {
                    'id': node.treenodeid, 
                    'name': node.firstname, 
                    'username': node.user.username if node.user else None, 
                    'picture': None, 
                    'gender': node.gender,
                    'parents': [], 'siblings': [], 'spouses': [], 'children': []
                } 
       
            relations = FamilyRelation.objects.filter(family=family)
            for relation in relations:
                fid = relation.from_treenode.treenodeid
                tid = relation.to_treenode.treenodeid
                
                if relation.relation_type == RelationType.Parent:
                    result_dict[fid]['parents'].append({'id': tid, 'type': 'blood'})
                    result_dict[tid]['children'].append({'id': fid, 'type': 'blood'})
                elif relation.relation_type == RelationType.Sibling:
                    result_dict[fid]['siblings'].append({'id': tid, 'type': 'blood'})
                    result_dict[tid]['siblings'].append({'id': fid, 'type': 'blood'})
                elif relation.relation_type == RelationType.Spouse:
                    result_dict[fid]['spouses'].append({'id': tid, 'type': 'married'})
                    result_dict[tid]['spouses'].append({'id': fid, 'type': 'married'})

            return Response({
                "message": "Fetched Successfully!", 
                "data": {
                    'rootnode': root_node.treenodeid,
                    'familytree': list(result_dict.values())
                }
            })
        except (User.DoesNotExist, TreeNode.DoesNotExist):
            return Response({"message": "User or Tree Node not found"}, status=status.HTTP_404_NOT_FOUND)

class FamilyApi(APIView):
    def get(self, request, format=None):
        families = Family.objects.all()
        serializer = FamilySerializer(families, many=True)
        return Response(serializer.data)

    def post(self, request, format=None):
        if not request.user or not request.user.is_superuser:
            return Response({"message": "Access Denied"}, status=status.HTTP_403_FORBIDDEN)

        try:
            serializer = FamilySerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response({"message": "Added Successfully!", "data": serializer.data}, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, pk, format=None):
        if not request.user or not request.user.is_superuser:
            return Response({"message": "Access Denied"}, status=status.HTTP_403_FORBIDDEN)

        try:
            family = Family.objects.get(familyid=pk)
            serializer = FamilySerializer(family, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({"message": "Updated Successfully!", "data": serializer.data})
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Family.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, pk, format=None): 
        if not request.user or not request.user.is_superuser:
            return Response({"message": "Access Denied"}, status=status.HTTP_403_FORBIDDEN)

        try:
            family = Family.objects.get(familyid=pk)
            family.delete()
            return Response({"message": "Deleted Successfully"}) 
        except Family.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

class TreeNodeApi(APIView):
    def get(self, request, pk, format=None):
        try:
            family = Family.objects.get(unique_name=pk)
            treenodes = TreeNode.objects.filter(family=family)
            serializer = TreeNodeSerializer(treenodes, many=True)
            return Response(serializer.data)
        except Family.DoesNotExist:
            return Response({"message": "Family not found"}, status=status.HTTP_404_NOT_FOUND)

    def post(self, request, format=None): 
        if not request.user or not request.user.is_superuser:
            return Response({"message": "Access Denied"}, status=status.HTTP_403_FORBIDDEN)

        try:
            data = request.data
            family = Family.objects.get(unique_name=data.get('familyid')) if data.get('familyid') else None
            user = User.objects.get(username=data.get('username')) if data.get('username') else None
            gender = GenderType.Male if data.get('gender') == 'MALE' else GenderType.Female

            node = TreeNode(
                firstname=data.get('firstname'),
                lastname=data.get('lastname'),
                gender=gender,
                family=family,
                user=user
            )
            node.save()
            return Response({"message": "Added Successfully!", "data": TreeNodeSerializer(node).data}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk, format=None): 
        if not request.user or not request.user.is_superuser:
            return Response({"message": "Access Denied"}, status=status.HTTP_403_FORBIDDEN)

        try:
            node = TreeNode.objects.get(treenodeid=pk)
            node.delete()
            return Response({"message": "Deleted Successfully"}) 
        except TreeNode.DoesNotExist:
            return Response({"message": "Not found"}, status=status.HTTP_404_NOT_FOUND)

class FamilyRelationApi(APIView):
    def get(self, request, pk, format=None):
        try:
            treenode = TreeNode.objects.get(treenodeid=pk)
            family_name = treenode.family.unique_name
            result = []
            
            parent_rel = FamilyRelation.objects.filter(from_treenode=treenode, relation_type=RelationType.Parent)
            for rel in parent_rel:
                result.append({'from': rel.from_treenode.firstname, 'to': rel.to_treenode.firstname, 'relation_type': 'Parent'})
            
            if parent_rel.exists():
                a_parent = parent_rel[0].to_treenode
                siblings = FamilyRelation.objects.filter(to_treenode=a_parent, relation_type=RelationType.Parent).exclude(from_treenode=treenode)
                for rel in siblings:
                    result.append({'from': treenode.firstname, 'to': rel.from_treenode.firstname, 'relation_type': 'Sibling'})
            
            spouse_rel = FamilyRelation.objects.filter(Q(from_treenode=treenode) | Q(to_treenode=treenode), relation_type=RelationType.Spouse).first()
            if spouse_rel:
                other = spouse_rel.to_treenode if spouse_rel.from_treenode == treenode else spouse_rel.from_treenode
                result.append({'from': treenode.firstname, 'to': other.firstname, 'relation_type': 'Spouse'})

            children_rel = FamilyRelation.objects.filter(to_treenode=treenode, relation_type=RelationType.Parent)
            for rel in children_rel:
                result.append({'from': treenode.firstname, 'to': rel.from_treenode.firstname, 'relation_type': 'Children'})

            return Response({"message": "Fetched relations", "data": {'family': family_name, 'relations': result}})
        except TreeNode.DoesNotExist:
            return Response({"message": "Node not found"}, status=status.HTTP_404_NOT_FOUND)

    def post(self, request, format=None): 
        if not request.user or not request.user.is_superuser:
            return Response({"message": "Access Denied"}, status=status.HTTP_403_FORBIDDEN)
        
        try:
            data = request.data
            family = Family.objects.get(unique_name=data.get('family'))
            from_node = TreeNode.objects.get(treenodeid=data.get('from'), family=family)
            to_node = TreeNode.objects.get(treenodeid=data.get('to'), family=family)
            
            rel_type_str = data.get('relation_type')
            rel_type = RelationType.Parent if rel_type_str == 'Parent' else \
                       RelationType.Sibling if rel_type_str == 'Sibling' else \
                       RelationType.Spouse if rel_type_str == 'Spouse' else None
            
            if not rel_type:
                return Response({"message": "Invalid relation type"}, status=status.HTTP_400_BAD_REQUEST)

            relation, created = FamilyRelation.objects.update_or_create(
                from_treenode=from_node, to_treenode=to_node, family=family,
                defaults={'relation_type': rel_type}
            )
            return Response({"message": "Relation processed", "data": data})  
        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, format=None): 
        if not request.user or not request.user.is_superuser:
            return Response({"message": "Access Denied"}, status=status.HTTP_403_FORBIDDEN)

        try:
            data = request.data
            rel_type = RelationType.Parent if data.get('relation_type') == 'Parent' else RelationType.Sibling
            FamilyRelation.objects.filter(
                family__unique_name=data.get('family'),
                from_treenode__firstname=data.get('from'),
                to_treenode__firstname=data.get('to'), 
                relation_type=rel_type
            ).delete()
            return Response({"message": "Deleted Successfully"}) 
        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)
            

