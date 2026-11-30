from sqlalchemy.orm import Session
from typing import Optional,Literal
from src.extensions import db
from src.models.feature_flag import FeatureFlag

class FeatureFlagsRepository:


    # DEFAULT_VALUES = {
    #     "is_file_load_executing" : "FALSE",
    #     "is_file_load_enabled" : "TRUE",
    #     "is_historify_executing":"FALSE",
    #     "is_historify_enabled" : "TRUE",
    #     "is_pl_executing":"FALSE",
    #     "is_pl_enabled" : "TRUE"        
    # }

    def __init__(self, session: Optional[Session]= None):
        self.session = session if session else db.session


    def get_value_by_flag_name(self, flag_name:Literal["is_file_load_executing", "is_file_load_enabled", 
                                                       "is_historify_executing", "is_historify_enabled",
                                                       "is_pl_executing", "is_pl_enabled"]):

        return self.session.query(FeatureFlag.value).filter(FeatureFlag.name == flag_name).scalar()
    

    def save_value_by_flag_name(self, flag_name:Literal["is_file_load_executing", "is_file_load_enabled", 
                                                       "is_historify_executing", "is_historify_enabled",
                                                       "is_pl_executing", "is_pl_enabled"], value: str):

        flag = FeatureFlag(
            name= flag_name,
            value=value
        )

        self.session.merge(flag)
        self.session.commit()

        return 
    

    def update_flag(self, flag_instance: FeatureFlag):

        existing_flag = self.session.query(FeatureFlag)\
            .filter(FeatureFlag.name == flag_instance.name).one_or_none()
        
        if not existing_flag:
            raise ValueError(f"Feature flag with name '{flag_instance.name}' does not exist.")
        
        existing_flag.value = flag_instance.value
        self.session.commit()

        return

    def get_value_by_flag_updated_date(self, flag_name:Literal["is_file_load_executing", "is_file_load_enabled", 
                                                       "is_historify_executing", "is_historify_enabled",
                                                       "is_pl_executing", "is_pl_enabled"]):

        return self.session.query(FeatureFlag.updated_at).filter(FeatureFlag.name == flag_name).scalar()